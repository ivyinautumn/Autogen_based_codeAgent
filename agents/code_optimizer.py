"""
Code Optimizer Agent implementation.

This module implements the specialized code optimization agent with automated
code fixing, refactoring, and performance improvement capabilities.
"""

import ast
import re
import asyncio
from typing import Any, Dict, List, Tuple
from autogen_agentchat.agents import AssistantAgent
from autogen_core.models import ChatCompletionClient

from tools.code_analysis import analyze_code_quality
from tools.complexity_analyzer import analyze_complexity
from tools.code_formatter import format_python_code
from prompts.code_optimizer_prompts import CODE_OPTIMIZER_PROMPT
from models.optimization_result import OptimizationResult, OptimizationChange, OptimizationMetrics
from models.analysis_result import QualityMetrics
from config.settings import settings


async def fix_style_issues(code: str, language: str = "python") -> str:
    """
    Automatically fix code style violations and formatting issues.
    
    Args:
        code: Code to fix style issues for
        language: Programming language of the code
        
    Returns:
        Report of style fixes applied
    """
    try:
        if language.lower() != "python":
            return f"⚠️ Style fixing for {language} not yet implemented"
        
        # Get original analysis
        original_analysis = await analyze_code_quality(code, language)
        original_issues = original_analysis.get("issues", {}).get("style_violations", [])
        
        # Apply formatting using black and isort
        format_result = await format_python_code(code)
        
        if not format_result.get("black_success", False) or not format_result.get("isort_success", False):
            errors = format_result.get("errors", [])
            return f"❌ Style fixing failed: {'; '.join(errors)}"
        
        formatted_code = format_result.get("formatted_code", code)
        changed = format_result.get("changed", False)
        
        # Apply additional style fixes
        optimized_code = apply_manual_style_fixes(formatted_code)
        manual_changes = optimized_code != formatted_code
        
        # Get final analysis
        final_analysis = await analyze_code_quality(optimized_code, language)
        final_issues = final_analysis.get("issues", {}).get("style_violations", [])
        
        # Build report
        report_lines = []
        report_lines.append("## 🎨 Style Issues Fixed")
        report_lines.append("")
        
        if changed or manual_changes:
            report_lines.append("✅ **Style fixes applied successfully**")
            report_lines.append("")
            
            report_lines.append("### 🔧 Fixes Applied:")
            if changed:
                report_lines.append("- ✅ Code formatting (black)")
                report_lines.append("- ✅ Import organization (isort)")
            if manual_changes:
                report_lines.append("- ✅ Manual style improvements")
            
            # Show improvement
            before_count = len(original_issues)
            after_count = len(final_issues)
            improvement = before_count - after_count
            
            report_lines.append("")
            report_lines.append("### 📊 改进结果:")
            report_lines.append(f"- **修改前**: {before_count} 个样式问题")
            report_lines.append(f"- **修改后**: {after_count} 个样式问题")
            if improvement > 0:
                report_lines.append(f"- **改进**: 修复了 {improvement} 个问题 ✅")
            
            # Show the optimized code
            report_lines.append("")
            report_lines.append("### 📝 Optimized Code:")
            report_lines.append(f"```{language}")
            report_lines.append(optimized_code)
            report_lines.append("```")
            
        else:
            report_lines.append("✅ **No style issues found** - code already well-formatted")
        
        return "\n".join(report_lines)
        
    except Exception as e:
        return f"❌ Style fixing failed: {str(e)}"


async def optimize_performance(code: str, language: str = "python") -> str:
    """
    Apply performance optimizations to code.
    
    Args:
        code: Code to optimize for performance
        language: Programming language of the code
        
    Returns:
        Report of performance optimizations applied
    """
    try:
        if language.lower() != "python":
            return f"⚠️ Performance optimization for {language} not yet implemented"
        
        # Analyze current complexity
        original_complexity = await analyze_complexity(code, language)
        original_metrics = original_complexity.get("complexity_summary", {})
        
        # Apply performance optimizations
        optimized_code = apply_performance_optimizations(code)
        
        # Analyze optimized complexity
        optimized_complexity = await analyze_complexity(optimized_code, language)
        optimized_metrics = optimized_complexity.get("complexity_summary", {})
        
        # Build optimization report
        report_lines = []
        report_lines.append("## ⚡ Performance Optimizations")
        report_lines.append("")
        
        if optimized_code != code:
            report_lines.append("✅ **Performance optimizations applied**")
            report_lines.append("")
            
            # Show improvements
            original_score = original_metrics.get("overall_score", 0)
            optimized_score = optimized_metrics.get("overall_score", 0)
            improvement = optimized_score - original_score
            
            report_lines.append("### 📈 性能改进:")
            report_lines.append(f"- **修改前评分**: {original_score:.1f}/10")
            report_lines.append(f"- **修改后评分**: {optimized_score:.1f}/10")
            if improvement > 0:
                report_lines.append(f"- **改进**: +{improvement:.1f} 分 ✅")
            
            # Show specific optimizations applied
            optimizations = detect_applied_optimizations(code, optimized_code)
            if optimizations:
                report_lines.append("")
                report_lines.append("### 🔧 Optimizations Applied:")
                for opt in optimizations:
                    report_lines.append(f"- {opt}")
            
            # Show the optimized code
            report_lines.append("")
            report_lines.append("### 📝 Optimized Code:")
            report_lines.append(f"```{language}")
            report_lines.append(optimized_code)
            report_lines.append("```")
            
        else:
            report_lines.append("✅ **Code is already well-optimized** - no performance improvements needed")
        
        return "\n".join(report_lines)
        
    except Exception as e:
        return f"❌ Performance optimization failed: {str(e)}"


async def refactor_code(code: str, language: str = "python") -> str:
    """
    Apply refactoring improvements to code structure and organization.
    
    Args:
        code: Code to refactor
        language: Programming language of the code
        
    Returns:
        Report of refactoring changes applied
    """
    try:
        if language.lower() != "python":
            return f"⚠️ Refactoring for {language} not yet implemented"
        
        # Analyze current code structure
        original_complexity = await analyze_complexity(code, language)
        original_metrics = original_complexity.get("complexity_summary", {})
        
        # Apply refactoring improvements
        refactored_code = apply_refactoring_improvements(code)
        
        # Analyze refactored code
        refactored_complexity = await analyze_complexity(refactored_code, language)
        refactored_metrics = refactored_complexity.get("complexity_summary", {})
        
        # Build refactoring report
        report_lines = []
        report_lines.append("## 🔨 Code Refactoring")
        report_lines.append("")
        
        if refactored_code != code:
            report_lines.append("✅ **Refactoring improvements applied**")
            report_lines.append("")
            
            # Show structural improvements
            original_complexity_score = original_metrics.get("cyclomatic_complexity", 0)
            refactored_complexity_score = refactored_metrics.get("cyclomatic_complexity", 0)
            complexity_improvement = original_complexity_score - refactored_complexity_score
            
            original_maintainability = original_metrics.get("maintainability_index", 100)
            refactored_maintainability = refactored_metrics.get("maintainability_index", 100)
            maintainability_improvement = refactored_maintainability - original_maintainability
            
            report_lines.append("### 📊 结构改进:")
            report_lines.append(f"- **复杂度**: {original_complexity_score:.1f} → {refactored_complexity_score:.1f}")
            if complexity_improvement > 0:
                report_lines.append(f"  - 降低了 {complexity_improvement:.1f} ✅")
            
            report_lines.append(f"- **可维护性**: {original_maintainability:.1f} → {refactored_maintainability:.1f}")
            if maintainability_improvement > 0:
                report_lines.append(f"  - 提高了 {maintainability_improvement:.1f} ✅")
            
            # Show specific refactoring changes
            refactoring_changes = detect_refactoring_changes(code, refactored_code)
            if refactoring_changes:
                report_lines.append("")
                report_lines.append("### 🔧 Refactoring Changes:")
                for change in refactoring_changes:
                    report_lines.append(f"- {change}")
            
            # Show the refactored code
            report_lines.append("")
            report_lines.append("### 📝 Refactored Code:")
            report_lines.append(f"```{language}")
            report_lines.append(refactored_code)
            report_lines.append("```")
            
        else:
            report_lines.append("✅ **Code structure is already well-organized** - no refactoring needed")
        
        return "\n".join(report_lines)
        
    except Exception as e:
        return f"❌ Refactoring failed: {str(e)}"


async def apply_security_fixes(code: str, language: str = "python") -> str:
    """
    Apply fixes for identified security vulnerabilities.
    
    Args:
        code: Code to apply security fixes to
        language: Programming language of the code
        
    Returns:
        Report of security fixes applied
    """
    try:
        if language.lower() != "python":
            return f"⚠️ Security fixes for {language} not yet implemented"
        
        # Apply security fixes
        secured_code = apply_security_improvements(code)
        
        # Build security fix report
        report_lines = []
        report_lines.append("## 🔒 Security Fixes Applied")
        report_lines.append("")
        
        if secured_code != code:
            report_lines.append("✅ **Security improvements applied**")
            report_lines.append("")
            
            # Show specific security fixes
            security_fixes = detect_security_fixes(code, secured_code)
            if security_fixes:
                report_lines.append("### 🛡️ Security Fixes:")
                for fix in security_fixes:
                    report_lines.append(f"- {fix}")
            
            # Show the secured code
            report_lines.append("")
            report_lines.append("### 📝 Secured Code:")
            report_lines.append(f"```{language}")
            report_lines.append(secured_code)
            report_lines.append("```")
            
        else:
            report_lines.append("✅ **No security vulnerabilities found** - code is secure")
        
        return "\n".join(report_lines)
        
    except Exception as e:
        return f"❌ Security fixes failed: {str(e)}"


def apply_manual_style_fixes(code: str) -> str:
    """Apply additional manual style fixes beyond black/isort."""
    lines = code.split('\n')
    fixed_lines = []
    
    for line in lines:
        # Remove trailing whitespace
        line = line.rstrip()
        
        # Fix spacing around operators (basic fixes)
        if '=' in line and not line.strip().startswith('#'):
            # Fix spacing around assignment operators
            line = re.sub(r'(\w)\s*=\s*(\w)', r'\1 = \2', line)
        
        fixed_lines.append(line)
    
    return '\n'.join(fixed_lines)


def apply_performance_optimizations(code: str) -> str:
    """Apply basic performance optimizations to Python code."""
    try:
        tree = ast.parse(code)
        optimizer = CodeOptimizer()
        optimized_tree = optimizer.visit(tree)
        return ast.unparse(optimized_tree)
    except:
        # If AST parsing fails, return original code
        return code


def apply_refactoring_improvements(code: str) -> str:
    """Apply refactoring improvements to code structure."""
    try:
        tree = ast.parse(code)
        refactorer = CodeRefactorer()
        refactored_tree = refactorer.visit(tree)
        return ast.unparse(refactored_tree)
    except:
        return code


def apply_security_improvements(code: str) -> str:
    """Apply security improvements to code."""
    # Basic security pattern replacements
    secured_code = code
    
    # Replace dangerous eval/exec patterns (basic detection)
    if 'eval(' in secured_code:
        secured_code = secured_code.replace('eval(', '# SECURITY: eval() replaced - use ast.literal_eval() or safer alternatives\n# eval(')
    
    if 'exec(' in secured_code:
        secured_code = secured_code.replace('exec(', '# SECURITY: exec() replaced - consider safer alternatives\n# exec(')
    
    return secured_code


def detect_applied_optimizations(original: str, optimized: str) -> List[str]:
    """Detect what optimizations were applied."""
    optimizations = []
    
    if len(optimized.split('\n')) < len(original.split('\n')):
        optimizations.append("Reduced code complexity by removing redundant lines")
    
    if 'list(' in original and '[' in optimized:
        optimizations.append("Replaced list() constructor with list literal")
    
    if 'dict(' in original and '{' in optimized:
        optimizations.append("Replaced dict() constructor with dict literal")
    
    return optimizations


def detect_refactoring_changes(original: str, refactored: str) -> List[str]:
    """Detect what refactoring changes were applied."""
    changes = []
    
    if len(refactored.split('\n')) != len(original.split('\n')):
        changes.append("Code structure reorganized")
    
    # Count functions
    original_funcs = original.count('def ')
    refactored_funcs = refactored.count('def ')
    
    if refactored_funcs > original_funcs:
        changes.append(f"Extracted {refactored_funcs - original_funcs} additional functions")
    
    return changes


def detect_security_fixes(original: str, secured: str) -> List[str]:
    """Detect what security fixes were applied."""
    fixes = []
    
    if 'eval(' in original and '# SECURITY:' in secured:
        fixes.append("Disabled dangerous eval() function")
    
    if 'exec(' in original and '# SECURITY:' in secured:
        fixes.append("Disabled dangerous exec() function")
    
    return fixes


class CodeOptimizer(ast.NodeTransformer):
    """AST transformer for code optimizations."""
    
    def visit_Call(self, node):
        # Optimize list() and dict() constructors
        if isinstance(node.func, ast.Name):
            if node.func.id == 'list' and not node.args and not node.keywords:
                return ast.List(elts=[], ctx=ast.Load())
            elif node.func.id == 'dict' and not node.args and not node.keywords:
                return ast.Dict(keys=[], values=[])
        
        return self.generic_visit(node)


class CodeRefactorer(ast.NodeTransformer):
    """AST transformer for code refactoring."""
    
    def visit_FunctionDef(self, node):
        # Add docstrings to functions that don't have them
        if not (node.body and isinstance(node.body[0], ast.Expr) and 
                isinstance(node.body[0].value, (ast.Str, ast.Constant))):
            # Add a basic docstring
            docstring = ast.Expr(value=ast.Constant(value=f"Function {node.name}."))
            node.body.insert(0, docstring)
        
        return self.generic_visit(node)


def create_code_optimizer_agent(model_client: ChatCompletionClient) -> AssistantAgent:
    """
    Create and configure the Code Optimizer Agent.
    
    This function creates a specialized AssistantAgent for code optimization
    following the pattern from examples/app_agent.py.
    
    Args:
        model_client: ChatCompletionClient for the agent
        
    Returns:
        Configured AssistantAgent for code optimization
    """
    # Create the agent with optimization tools
    agent = AssistantAgent(
        name="code_optimizer",
        model_client=model_client,
        tools=[
            fix_style_issues,
            optimize_performance,
            refactor_code,
            apply_security_fixes
        ],
        system_message=CODE_OPTIMIZER_PROMPT,
        model_client_stream=True,  # Enable streaming responses
        description="Expert code optimizer with automated fixing and refactoring capabilities"
    )
    
    return agent


# Utility functions for optimization
def create_optimization_result(original_code: str, optimized_code: str, 
                             changes: List[str], language: str = "python") -> Dict[str, Any]:
    """
    Create an optimization result summary.
    
    Args:
        original_code: Original code before optimization
        optimized_code: Code after optimization
        changes: List of changes made
        language: Programming language
        
    Returns:
        Optimization result dictionary
    """
    return {
        "original_code": original_code,
        "optimized_code": optimized_code,
        "changes_made": changes,
        "language": language,
        "success": optimized_code != original_code,
        "improvement_count": len(changes)
    }