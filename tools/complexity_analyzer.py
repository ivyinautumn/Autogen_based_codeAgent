"""
Code complexity analysis using radon and Python AST.

This module provides complexity metrics and maintainability index calculations
for code quality assessment.
"""

import ast
import asyncio
import json
import tempfile
import os
from typing import Dict, Any, List, Optional
from pathlib import Path

from config.settings import settings


class ComplexityMetrics:
    """Container for complexity analysis results."""
    
    def __init__(self):
        self.cyclomatic_complexity: float = 0.0
        self.cognitive_complexity: float = 0.0
        self.maintainability_index: float = 100.0
        self.halstead_metrics: Dict[str, float] = {}
        self.lines_of_code: int = 0
        self.logical_lines: int = 0
        self.comment_lines: int = 0
        self.blank_lines: int = 0
        self.functions_count: int = 0
        self.classes_count: int = 0


async def run_radon_complexity_analysis(file_path: str) -> Dict[str, Any]:
    """
    Run radon complexity analysis on code file.
    
    Args:
        file_path: Path to the Python file to analyze
        
    Returns:
        Dict containing radon complexity metrics
    """
    try:
        # Run cyclomatic complexity analysis
        cc_process = await asyncio.create_subprocess_exec(
            "python", "-m", "radon", "cc", "-j", file_path,
            stdout=asyncio.subprocess.PIPE,
            stderr=asyncio.subprocess.PIPE
        )
        cc_stdout, cc_stderr = await cc_process.communicate()
        
        # Run maintainability index analysis
        mi_process = await asyncio.create_subprocess_exec(
            "python", "-m", "radon", "mi", "-j", file_path,
            stdout=asyncio.subprocess.PIPE,
            stderr=asyncio.subprocess.PIPE
        )
        mi_stdout, mi_stderr = await mi_process.communicate()
        
        # Run Halstead metrics analysis
        hal_process = await asyncio.create_subprocess_exec(
            "python", "-m", "radon", "hal", "-j", file_path,
            stdout=asyncio.subprocess.PIPE,
            stderr=asyncio.subprocess.PIPE
        )
        hal_stdout, hal_stderr = await hal_process.communicate()
        
        # Run raw metrics analysis
        raw_process = await asyncio.create_subprocess_exec(
            "python", "-m", "radon", "raw", "-j", file_path,
            stdout=asyncio.subprocess.PIPE,
            stderr=asyncio.subprocess.PIPE
        )
        raw_stdout, raw_stderr = await raw_process.communicate()
        
        # Parse results
        results = {
            "cyclomatic_complexity": {},
            "maintainability_index": {},
            "halstead_metrics": {},
            "raw_metrics": {}
        }
        
        if cc_stdout:
            try:
                results["cyclomatic_complexity"] = json.loads(cc_stdout.decode())
            except json.JSONDecodeError:
                pass
        
        if mi_stdout:
            try:
                results["maintainability_index"] = json.loads(mi_stdout.decode())
            except json.JSONDecodeError:
                pass
        
        if hal_stdout:
            try:
                results["halstead_metrics"] = json.loads(hal_stdout.decode())
            except json.JSONDecodeError:
                pass
        
        if raw_stdout:
            try:
                results["raw_metrics"] = json.loads(raw_stdout.decode())
            except json.JSONDecodeError:
                pass
        
        return results
        
    except Exception as e:
        return {"error": f"Radon analysis failed: {str(e)}"}


def analyze_ast_structure(code: str) -> Dict[str, Any]:
    """
    Analyze code structure using Python AST.
    
    Args:
        code: Source code to analyze
        
    Returns:
        Dict containing AST-based structural metrics
    """
    try:
        # Parse code into AST
        tree = ast.parse(code)
        
        # Initialize counters
        metrics = {
            "functions": 0,
            "classes": 0,
            "methods": 0,
            "variables": 0,
            "imports": 0,
            "control_structures": 0,
            "nested_functions": 0,
            "max_nesting_depth": 0,
            "docstring_coverage": 0.0
        }
        
        # AST visitor to collect metrics
        class CodeAnalyzer(ast.NodeVisitor):
            def __init__(self):
                self.nesting_depth = 0
                self.max_depth = 0
                self.function_nodes = []
                self.class_nodes = []
                
            def visit_FunctionDef(self, node):
                metrics["functions"] += 1
                self.function_nodes.append(node)
                
                # Check for docstring
                if (node.body and isinstance(node.body[0], ast.Expr) and 
                    isinstance(node.body[0].value, ast.Str)):
                    metrics["docstring_coverage"] += 1
                
                # Check nesting depth
                self.nesting_depth += 1
                self.max_depth = max(self.max_depth, self.nesting_depth)
                
                self.generic_visit(node)
                self.nesting_depth -= 1
            
            def visit_AsyncFunctionDef(self, node):
                self.visit_FunctionDef(node)
            
            def visit_ClassDef(self, node):
                metrics["classes"] += 1
                self.class_nodes.append(node)
                
                # Check for docstring
                if (node.body and isinstance(node.body[0], ast.Expr) and 
                    isinstance(node.body[0].value, ast.Str)):
                    metrics["docstring_coverage"] += 1
                
                self.generic_visit(node)
            
            def visit_Import(self, node):
                metrics["imports"] += len(node.names)
                self.generic_visit(node)
            
            def visit_ImportFrom(self, node):
                metrics["imports"] += len(node.names)
                self.generic_visit(node)
            
            def visit_If(self, node):
                metrics["control_structures"] += 1
                self.nesting_depth += 1
                self.max_depth = max(self.max_depth, self.nesting_depth)
                self.generic_visit(node)
                self.nesting_depth -= 1
            
            def visit_For(self, node):
                metrics["control_structures"] += 1
                self.nesting_depth += 1
                self.max_depth = max(self.max_depth, self.nesting_depth)
                self.generic_visit(node)
                self.nesting_depth -= 1
            
            def visit_While(self, node):
                metrics["control_structures"] += 1
                self.nesting_depth += 1
                self.max_depth = max(self.max_depth, self.nesting_depth)
                self.generic_visit(node)
                self.nesting_depth -= 1
            
            def visit_Try(self, node):
                metrics["control_structures"] += 1
                self.generic_visit(node)
            
            def visit_With(self, node):
                metrics["control_structures"] += 1
                self.generic_visit(node)
        
        # Analyze the AST
        analyzer = CodeAnalyzer()
        analyzer.visit(tree)
        
        # Calculate docstring coverage percentage
        total_definitions = metrics["functions"] + metrics["classes"]
        if total_definitions > 0:
            metrics["docstring_coverage"] = (metrics["docstring_coverage"] / total_definitions) * 100.0
        
        metrics["max_nesting_depth"] = analyzer.max_depth
        
        # Count methods (functions inside classes)
        for class_node in analyzer.class_nodes:
            for node in ast.walk(class_node):
                if isinstance(node, ast.FunctionDef):
                    metrics["methods"] += 1
        
        return metrics
        
    except SyntaxError as e:
        return {"error": f"Syntax error in code: {str(e)}"}
    except Exception as e:
        return {"error": f"AST analysis failed: {str(e)}"}


async def analyze_complexity(code: str, language: str = "python") -> Dict[str, Any]:
    """
    Comprehensive complexity analysis using radon and AST.
    
    Args:
        code: Source code to analyze
        language: Programming language (currently supports 'python')
        
    Returns:
        Dict containing comprehensive complexity metrics
    """
    if language.lower() != "python":
        return {
            "supported": False,
            "message": f"Language '{language}' is not yet supported for complexity analysis"
        }
    
    # Create temporary file for radon analysis
    with tempfile.NamedTemporaryFile(mode='w', suffix='.py', delete=False) as f:
        f.write(code)
        temp_path = f.name
    
    try:
        # Run radon analysis
        radon_results = await run_radon_complexity_analysis(temp_path)
        
        # Run AST analysis
        ast_results = analyze_ast_structure(code)
        
        # Calculate overall complexity metrics
        complexity_metrics = calculate_complexity_metrics(radon_results, ast_results)
        
        return {
            "code": code,
            "language": language,
            "radon_metrics": radon_results,
            "ast_metrics": ast_results,
            "complexity_summary": complexity_metrics,
            "recommendations": generate_complexity_recommendations(complexity_metrics)
        }
        
    finally:
        # Clean up temporary file
        if os.path.exists(temp_path):
            os.unlink(temp_path)


def calculate_complexity_metrics(radon_results: Dict[str, Any], ast_results: Dict[str, Any]) -> Dict[str, Any]:
    """
    Calculate unified complexity metrics from radon and AST analysis.
    
    Args:
        radon_results: Results from radon analysis
        ast_results: Results from AST analysis
        
    Returns:
        Dict containing calculated complexity metrics
    """
    metrics = {
        "cyclomatic_complexity": 0.0,
        "maintainability_index": 100.0,
        "cognitive_complexity": 0.0,
        "structural_complexity": 0.0,
        "lines_of_code": 0,
        "logical_lines": 0,
        "functions_count": ast_results.get("functions", 0),
        "classes_count": ast_results.get("classes", 0),
        "nesting_depth": ast_results.get("max_nesting_depth", 0),
        "docstring_coverage": ast_results.get("docstring_coverage", 0.0),
        "overall_score": 0.0
    }
    
    # Extract cyclomatic complexity from radon
    cc_data = radon_results.get("cyclomatic_complexity", {})
    if cc_data and not radon_results.get("error"):
        # Average complexity across all functions
        complexities = []
        for file_data in cc_data.values():
            if isinstance(file_data, list):
                for item in file_data:
                    if isinstance(item, dict) and "complexity" in item:
                        complexities.append(item["complexity"])
        
        if complexities:
            metrics["cyclomatic_complexity"] = sum(complexities) / len(complexities)
    
    # Extract maintainability index from radon
    mi_data = radon_results.get("maintainability_index", {})
    if mi_data and not radon_results.get("error"):
        for file_data in mi_data.values():
            if isinstance(file_data, dict) and "mi" in file_data:
                metrics["maintainability_index"] = file_data["mi"]
                break
    
    # Extract raw metrics from radon
    raw_data = radon_results.get("raw_metrics", {})
    if raw_data and not radon_results.get("error"):
        for file_data in raw_data.values():
            if isinstance(file_data, dict):
                metrics["lines_of_code"] = file_data.get("loc", 0)
                metrics["logical_lines"] = file_data.get("lloc", 0)
                break
    
    # Calculate cognitive complexity based on control structures and nesting
    control_structures = ast_results.get("control_structures", 0)
    nesting_factor = min(ast_results.get("max_nesting_depth", 0) * 0.5, 3.0)
    metrics["cognitive_complexity"] = control_structures + nesting_factor
    
    # Calculate structural complexity
    functions = ast_results.get("functions", 0)
    classes = ast_results.get("classes", 0)
    imports = ast_results.get("imports", 0)
    metrics["structural_complexity"] = (functions * 0.3) + (classes * 0.5) + (imports * 0.1)
    
    # Calculate overall score (0-10 scale, higher is better)
    mi_score = min(metrics["maintainability_index"] / 10.0, 10.0)
    cc_penalty = min(metrics["cyclomatic_complexity"] * 0.5, 5.0)
    nesting_penalty = min(metrics["nesting_depth"] * 0.3, 3.0)
    docstring_bonus = min(metrics["docstring_coverage"] / 20.0, 2.0)
    
    metrics["overall_score"] = max(0.0, mi_score - cc_penalty - nesting_penalty + docstring_bonus)
    
    return metrics


async def calculate_maintainability_index(code: str) -> float:
    """
    Calculate maintainability index for code.
    
    Args:
        code: Source code to analyze
        
    Returns:
        Maintainability index (0-100, higher is better)
    """
    complexity_result = await analyze_complexity(code)
    return complexity_result.get("complexity_summary", {}).get("maintainability_index", 0.0)


def generate_complexity_recommendations(metrics: Dict[str, Any]) -> List[str]:
    """
    Generate recommendations based on complexity metrics.
    
    Args:
        metrics: Complexity metrics dictionary
        
    Returns:
        List of improvement recommendations
    """
    recommendations = []
    
    # Cyclomatic complexity recommendations
    if metrics.get("cyclomatic_complexity", 0) > 10:
        recommendations.append("High cyclomatic complexity detected. Consider breaking down complex functions into smaller, focused functions.")
    
    # Maintainability index recommendations
    if metrics.get("maintainability_index", 100) < 70:
        recommendations.append("Low maintainability index. Refactor code to improve readability and reduce complexity.")
    
    # Nesting depth recommendations
    if metrics.get("nesting_depth", 0) > 4:
        recommendations.append("High nesting depth detected. Consider using early returns or extracting nested logic into separate functions.")
    
    # Docstring recommendations
    if metrics.get("docstring_coverage", 100) < 50:
        recommendations.append("Low docstring coverage. Add comprehensive docstrings to improve code documentation.")
    
    # Function count recommendations
    if metrics.get("functions_count", 0) > 50:
        recommendations.append("Large number of functions detected. Consider organizing code into multiple modules or classes.")
    
    # Overall score recommendations
    if metrics.get("overall_score", 10) < 5:
        recommendations.append("Overall code quality score is low. Focus on reducing complexity and improving structure.")
    
    return recommendations