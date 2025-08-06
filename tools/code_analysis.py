"""
Comprehensive code analysis tools using pylint, flake8, and bandit.

This module provides async functions for static code analysis following 
the pattern from examples/app_agent.py get_weather function.
"""

import asyncio
import json
import os
import tempfile
from typing import Dict, List, Any, Optional
from pathlib import Path

from config.settings import settings


class AnalysisResult:
    """Container for code analysis results."""
    
    def __init__(self, tool_name: str, score: float, issues: List[Dict[str, Any]]):
        self.tool_name = tool_name
        self.score = score
        self.issues = issues
        self.passed = score >= 5.0  # Basic threshold


async def run_pylint_analysis(file_path: str) -> AnalysisResult:
    """
    Run pylint analysis on code file.
    
    Args:
        file_path: Path to the Python file to analyze
        
    Returns:
        AnalysisResult with pylint findings
    """
    try:
        # Build pylint command
        cmd = ["python", "-m", "pylint", "--output-format=json"]
        
        # Add config file if specified
        if settings.pylint_config_path and os.path.exists(settings.pylint_config_path):
            cmd.extend(["--rcfile", settings.pylint_config_path])
        
        cmd.append(file_path)
        
        # Run pylint analysis
        process = await asyncio.create_subprocess_exec(
            *cmd,
            stdout=asyncio.subprocess.PIPE,
            stderr=asyncio.subprocess.PIPE
        )
        
        stdout, stderr = await process.communicate()
        
        # Parse pylint JSON output
        issues = []
        score = 10.0  # Default perfect score
        
        if stdout:
            try:
                pylint_output = json.loads(stdout.decode())
                issues = pylint_output if isinstance(pylint_output, list) else []
                
                # Calculate score based on issues (simplified scoring)
                if issues:
                    error_count = sum(1 for issue in issues if issue.get('type') == 'error')
                    warning_count = sum(1 for issue in issues if issue.get('type') == 'warning')
                    score = max(0.0, 10.0 - (error_count * 2.0) - (warning_count * 0.5))
                
            except json.JSONDecodeError:
                # Handle cases where pylint doesn't return JSON
                issues = [{"message": "Pylint output parsing failed", "type": "error"}]
                score = 5.0
        
        return AnalysisResult("pylint", score, issues)
        
    except Exception as e:
        return AnalysisResult("pylint", 0.0, [{"message": f"Pylint execution failed: {str(e)}", "type": "error"}])


async def run_flake8_analysis(file_path: str) -> AnalysisResult:
    """
    Run flake8 style analysis on code file.
    
    Args:
        file_path: Path to the Python file to analyze
        
    Returns:
        AnalysisResult with flake8 findings
    """
    try:
        # Build flake8 command
        cmd = ["python", "-m", "flake8", "--format=json"]
        
        # Add config file if specified
        if settings.flake8_config_path and os.path.exists(settings.flake8_config_path):
            cmd.extend(["--config", settings.flake8_config_path])
        
        cmd.append(file_path)
        
        # Run flake8 analysis
        process = await asyncio.create_subprocess_exec(
            *cmd,
            stdout=asyncio.subprocess.PIPE,
            stderr=asyncio.subprocess.PIPE
        )
        
        stdout, stderr = await process.communicate()
        
        # Parse flake8 output
        issues = []
        score = 10.0  # Default perfect score
        
        if stdout:
            try:
                # Try to parse as JSON
                flake8_output = json.loads(stdout.decode())
                issues = flake8_output if isinstance(flake8_output, list) else []
            except json.JSONDecodeError:
                # Handle plain text output
                lines = stdout.decode().strip().split('\n')
                issues = [{"message": line, "type": "style"} for line in lines if line.strip()]
        
        # Calculate score based on number of issues
        if issues:
            score = max(0.0, 10.0 - len(issues) * 0.5)
        
        return AnalysisResult("flake8", score, issues)
        
    except Exception as e:
        return AnalysisResult("flake8", 0.0, [{"message": f"Flake8 execution failed: {str(e)}", "type": "error"}])


async def run_bandit_analysis(file_path: str) -> AnalysisResult:
    """
    Run bandit security analysis on code file.
    
    Args:
        file_path: Path to the Python file to analyze
        
    Returns:
        AnalysisResult with bandit security findings
    """
    try:
        # Build bandit command
        cmd = ["python", "-m", "bandit", "-f", "json"]
        
        # Add config file if specified
        if settings.bandit_config_path and os.path.exists(settings.bandit_config_path):
            cmd.extend(["-c", settings.bandit_config_path])
        
        cmd.append(file_path)
        
        # Run bandit analysis
        process = await asyncio.create_subprocess_exec(
            *cmd,
            stdout=asyncio.subprocess.PIPE,
            stderr=asyncio.subprocess.PIPE
        )
        
        stdout, stderr = await process.communicate()
        
        # Parse bandit JSON output
        issues = []
        score = 10.0  # Default perfect score
        
        if stdout:
            try:
                bandit_output = json.loads(stdout.decode())
                raw_issues = bandit_output.get('results', [])
                
                # Filter and format issues
                for issue in raw_issues:
                    confidence = issue.get('issue_confidence', 'UNDEFINED')
                    severity = issue.get('issue_severity', 'UNDEFINED')
                    
                    # Apply confidence filtering
                    if confidence.lower() in ['medium', 'high']:
                        issues.append({
                            "message": issue.get('test_name', 'Security issue'),
                            "type": "security",
                            "severity": severity.lower(),
                            "confidence": confidence.lower(),
                            "line": issue.get('line_number', 0)
                        })
                
                # Calculate score based on security issues
                high_severity = sum(1 for issue in issues if issue.get('severity') == 'high')
                medium_severity = sum(1 for issue in issues if issue.get('severity') == 'medium')
                score = max(0.0, 10.0 - (high_severity * 3.0) - (medium_severity * 1.0))
                
            except json.JSONDecodeError:
                issues = [{"message": "Bandit output parsing failed", "type": "error"}]
                score = 5.0
        
        return AnalysisResult("bandit", score, issues)
        
    except Exception as e:
        return AnalysisResult("bandit", 5.0, [{"message": f"Bandit execution failed: {str(e)}", "type": "warning"}])


async def analyze_code_quality(code: str, language: str = "python") -> Dict[str, Any]:
    """
    Comprehensive code quality analysis using multiple tools.
    
    This follows the pattern from the PRP pseudocode for Task 2.
    
    Args:
        code: Source code to analyze
        language: Programming language (currently supports 'python')
        
    Returns:
        Dict containing comprehensive analysis results
    """
    if language.lower() != "python":
        return {
            "supported": False,
            "message": f"Language '{language}' is not yet supported",
            "analysis_results": []
        }
    
    results = []
    
    # GOTCHA: pylint requires temporary file for analysis (from PRP)
    with tempfile.NamedTemporaryFile(mode='w', suffix='.py', delete=False) as f:
        f.write(code)
        temp_path = f.name
    
    try:
        # Run all analysis tools in parallel for efficiency
        pylint_task = run_pylint_analysis(temp_path)
        flake8_task = run_flake8_analysis(temp_path)
        bandit_task = run_bandit_analysis(temp_path)
        
        # Wait for all analyses to complete
        pylint_result, flake8_result, bandit_result = await asyncio.gather(
            pylint_task, flake8_task, bandit_task
        )
        
        results = [pylint_result, flake8_result, bandit_result]
        
    finally:
        # CRITICAL: Clean up temp file (from PRP)
        if os.path.exists(temp_path):
            os.unlink(temp_path)
    
    # Aggregate results into structured format
    all_issues = []
    total_score = 0.0
    
    for result in results:
        all_issues.extend(result.issues)
        total_score += result.score
    
    # Calculate average score
    average_score = total_score / len(results) if results else 0.0
    
    # Categorize issues
    syntax_errors = [issue for issue in all_issues if issue.get('type') == 'error']
    style_violations = [issue for issue in all_issues if issue.get('type') in ['style', 'warning']]
    security_issues = [issue for issue in all_issues if issue.get('type') == 'security']
    
    # Determine if code passes quality checks
    quality_thresholds = settings.get_quality_thresholds()
    passed = (
        len(syntax_errors) == 0 and
        len(security_issues) <= quality_thresholds.max_security_issues and
        len(style_violations) <= quality_thresholds.max_style_violations and
        average_score >= quality_thresholds.max_complexity_score
    )
    
    # Generate recommendations
    recommendations = generate_recommendations(results)
    
    return {
        "code": code,
        "language": language,
        "analysis_results": [
            {
                "tool": result.tool_name,
                "score": result.score,
                "issues_count": len(result.issues),
                "passed": result.passed
            }
            for result in results
        ],
        "metrics": {
            "total_score": average_score,
            "syntax_errors": len(syntax_errors),
            "style_violations": len(style_violations),
            "security_issues": len(security_issues)
        },
        "issues": {
            "syntax_errors": syntax_errors[:5],  # Limit for context
            "style_violations": style_violations[:5],
            "security_issues": security_issues[:3]
        },
        "passed": passed,
        "recommendations": recommendations
    }


def generate_recommendations(results: List[AnalysisResult]) -> List[str]:
    """
    Generate improvement recommendations based on analysis results.
    
    Args:
        results: List of analysis results from different tools
        
    Returns:
        List of specific improvement recommendations
    """
    recommendations = []
    
    for result in results:
        if not result.passed:
            if result.tool_name == "pylint":
                recommendations.append("Fix pylint issues to improve code quality and maintainability")
            elif result.tool_name == "flake8":
                recommendations.append("Address style violations to follow PEP8 standards")
            elif result.tool_name == "bandit":
                recommendations.append("Fix security vulnerabilities identified by bandit scanner")
    
    # Add general recommendations
    if any(not result.passed for result in results):
        recommendations.append("Consider refactoring complex functions to improve readability")
        recommendations.append("Add comprehensive docstrings and type hints")
    
    return recommendations