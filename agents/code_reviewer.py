"""
Code Quality Analyzer Agent implementation.

This module implements the specialized code review agent with comprehensive
static analysis, complexity measurement, and security scanning capabilities.
"""

import asyncio
from typing import Any, Dict, List
from autogen_agentchat.agents import AssistantAgent
from autogen_core.models import ChatCompletionClient

from tools.code_analysis import analyze_code_quality
from tools.complexity_analyzer import analyze_complexity, calculate_maintainability_index
from tools.security_scanner import scan_security_vulnerabilities
from prompts.code_reviewer_prompts import CODE_REVIEWER_PROMPT
from models.analysis_result import AnalysisResult, QualityMetrics
from config.settings import settings


async def analyze_code_quality_comprehensive(code: str, language: str = "python") -> str:
    """
    Perform comprehensive code quality analysis using multiple tools.
    
    Args:
        code: Code to analyze for quality
        language: Programming language of the code
        
    Returns:
        Comprehensive quality analysis report
    """
    try:
        # Run comprehensive analysis
        analysis_result = await analyze_code_quality(code, language)
        
        if not analysis_result.get("supported", True):
            return f"❌ Language '{language}' is not yet supported for quality analysis"
        
        # Extract analysis data
        metrics = analysis_result.get("metrics", {})
        issues = analysis_result.get("issues", {})
        passed = analysis_result.get("passed", False)
        recommendations = analysis_result.get("recommendations", [])
        analysis_tools = analysis_result.get("analysis_results", [])
        
        # Build comprehensive report
        report_lines = []
        report_lines.append("## 📋 Code Quality Analysis Report")
        report_lines.append("")
        
        # Executive Summary
        report_lines.append("### 📊 Executive Summary")
        overall_score = metrics.get("total_score", 0)
        status = "PASSED ✅" if passed else "FAILED ❌"
        report_lines.append(f"- **Overall Quality Score**: {overall_score:.1f}/10")
        report_lines.append(f"- **Status**: {status}")
        
        # Issue counts
        syntax_errors = metrics.get("syntax_errors", 0)
        style_violations = metrics.get("style_violations", 0)
        security_issues = metrics.get("security_issues", 0)
        total_issues = syntax_errors + style_violations + security_issues
        
        report_lines.append(f"- **Total Issues**: {total_issues}")
        if syntax_errors > 0:
            report_lines.append(f"  - 🔴 Syntax Errors: {syntax_errors}")
        if security_issues > 0:
            report_lines.append(f"  - 🔴 Security Issues: {security_issues}")
        if style_violations > 0:
            report_lines.append(f"  - 🟡 Style Violations: {style_violations}")
        
        report_lines.append("")
        
        # Detailed Findings
        report_lines.append("### 🔍 Detailed Findings")
        
        # Critical Issues
        critical_issues = []
        if syntax_errors > 0:
            critical_issues.extend(issues.get("syntax_errors", [])[:3])
        if security_issues > 0:
            critical_issues.extend(issues.get("security_issues", [])[:3])
        
        if critical_issues:
            report_lines.append("#### 🔴 Critical Issues (Fix Immediately)")
            for i, issue in enumerate(critical_issues[:5], 1):
                if isinstance(issue, dict):
                    message = issue.get("message", str(issue))
                else:
                    message = str(issue)
                report_lines.append(f"{i}. {message}")
            report_lines.append("")
        
        # Style Issues
        style_issues = issues.get("style_violations", [])
        if style_issues:
            report_lines.append("#### 🟡 Style Issues (Address Soon)")
            for i, issue in enumerate(style_issues[:3], 1):
                if isinstance(issue, dict):
                    message = issue.get("message", str(issue))
                else:
                    message = str(issue)
                report_lines.append(f"{i}. {message}")
            report_lines.append("")
        
        # Tool-specific Results
        report_lines.append("### 🛠️ Analysis Tools Results")
        for tool_result in analysis_tools:
            tool_name = tool_result.get("tool", "Unknown")
            tool_score = tool_result.get("score", 0)
            tool_passed = tool_result.get("passed", False)
            issues_count = tool_result.get("issues_count", 0)
            
            status_icon = "✅" if tool_passed else "❌"
            report_lines.append(f"- **{tool_name.title()}**: {tool_score:.1f}/10 {status_icon} ({issues_count} issues)")
        
        report_lines.append("")
        
        # Recommendations
        if recommendations:
            report_lines.append("### 💡 Improvement Recommendations")
            for i, rec in enumerate(recommendations[:5], 1):
                report_lines.append(f"{i}. {rec}")
            report_lines.append("")
        
        return "\n".join(report_lines)
        
    except Exception as e:
        return f"❌ Comprehensive quality analysis failed: {str(e)}"


async def check_security_vulnerabilities(code: str, language: str = "python") -> str:
    """
    Perform detailed security vulnerability analysis.
    
    Args:
        code: Code to scan for security vulnerabilities
        language: Programming language of the code
        
    Returns:
        Security vulnerability analysis report
    """
    try:
        # Run security scan
        security_result = await scan_security_vulnerabilities(code, language)
        
        if not security_result.get("supported", True):
            return f"❌ Security scanning for '{language}' not supported"
        
        # Extract security data
        total_issues = security_result.get("total_issues", 0)
        issues_by_severity = security_result.get("issues_by_severity", {})
        security_score = security_result.get("security_score", 10)
        passed = security_result.get("passed", True)
        issues = security_result.get("issues", {})
        recommendations = security_result.get("recommendations", [])
        
        # Build security report
        report_lines = []
        report_lines.append("## 🔒 Security Vulnerability Analysis")
        report_lines.append("")
        
        # Security Summary
        status = "SECURE ✅" if passed else "VULNERABLE ❌"
        report_lines.append(f"**Security Status**: {status}")
        report_lines.append(f"**Security Score**: {security_score:.1f}/10")
        report_lines.append(f"**Total Vulnerabilities**: {total_issues}")
        report_lines.append("")
        
        # Breakdown by severity
        high_issues = issues_by_severity.get("high", 0)
        medium_issues = issues_by_severity.get("medium", 0)
        low_issues = issues_by_severity.get("low", 0)
        
        if high_issues > 0:
            report_lines.append(f"🔴 **High Severity**: {high_issues} critical vulnerabilities")
            high_vuln_list = issues.get("high_severity", [])
            for vuln in high_vuln_list[:3]:
                if isinstance(vuln, dict):
                    message = vuln.get("message", str(vuln))
                    line = vuln.get("line", "unknown")
                    report_lines.append(f"  - Line {line}: {message}")
            report_lines.append("")
        
        if medium_issues > 0:
            report_lines.append(f"🟡 **Medium Severity**: {medium_issues} moderate vulnerabilities")
            medium_vuln_list = issues.get("medium_severity", [])
            for vuln in medium_vuln_list[:2]:
                if isinstance(vuln, dict):
                    message = vuln.get("message", str(vuln))
                    line = vuln.get("line", "unknown")
                    report_lines.append(f"  - Line {line}: {message}")
            report_lines.append("")
        
        if low_issues > 0:
            report_lines.append(f"🔵 **Low Severity**: {low_issues} minor vulnerabilities")
            report_lines.append("")
        
        # Security Recommendations
        if recommendations:
            report_lines.append("### 🛡️ Security Recommendations")
            for i, rec in enumerate(recommendations[:3], 1):
                report_lines.append(f"{i}. {rec}")
        
        return "\n".join(report_lines)
        
    except Exception as e:
        return f"❌ Security analysis failed: {str(e)}"


async def measure_code_complexity(code: str, language: str = "python") -> str:
    """
    Measure and analyze code complexity metrics.
    
    Args:
        code: Code to analyze for complexity
        language: Programming language of the code
        
    Returns:
        Complexity analysis report with metrics and recommendations
    """
    try:
        # Run complexity analysis
        complexity_result = await analyze_complexity(code, language)
        
        if not complexity_result.get("supported", True):
            return f"❌ Complexity analysis for '{language}' not supported"
        
        # Extract complexity data
        summary = complexity_result.get("complexity_summary", {})
        ast_metrics = complexity_result.get("ast_metrics", {})
        recommendations = complexity_result.get("recommendations", [])
        
        # Build complexity report
        report_lines = []
        report_lines.append("## 📊 Code Complexity Analysis")
        report_lines.append("")
        
        # Key Metrics
        cyclomatic = summary.get("cyclomatic_complexity", 0)
        maintainability = summary.get("maintainability_index", 100)
        nesting_depth = summary.get("nesting_depth", 0)
        functions_count = summary.get("functions_count", 0)
        classes_count = summary.get("classes_count", 0)
        overall_score = summary.get("overall_score", 0)
        
        report_lines.append("### 📈 Complexity Metrics")
        report_lines.append(f"- **Cyclomatic Complexity**: {cyclomatic:.1f} (Target: < 10)")
        report_lines.append(f"- **Maintainability Index**: {maintainability:.1f}/100 (Target: > 70)")
        report_lines.append(f"- **Max Nesting Depth**: {nesting_depth} (Target: < 4)")
        report_lines.append(f"- **Functions Count**: {functions_count}")
        report_lines.append(f"- **Classes Count**: {classes_count}")
        report_lines.append(f"- **Overall Score**: {overall_score:.1f}/10")
        report_lines.append("")
        
        # Quality Assessment
        if overall_score >= 8:
            assessment = "✅ **Excellent** - Code has excellent complexity characteristics"
        elif overall_score >= 6:
            assessment = "✅ **Good** - Code complexity is within acceptable ranges"
        elif overall_score >= 4:
            assessment = "⚠️ **Acceptable** - Some complexity issues need attention"
        else:
            assessment = "❌ **Poor** - Significant complexity issues require refactoring"
        
        report_lines.append(f"### 🎯 Complexity Assessment")
        report_lines.append(assessment)
        report_lines.append("")
        
        # Detailed Metrics
        if ast_metrics:
            docstring_coverage = ast_metrics.get("docstring_coverage", 0)
            control_structures = ast_metrics.get("control_structures", 0)
            
            report_lines.append("### 📋 Code Structure Details")
            report_lines.append(f"- **Docstring Coverage**: {docstring_coverage:.1f}%")
            report_lines.append(f"- **Control Structures**: {control_structures}")
            report_lines.append("")
        
        # Complexity Recommendations
        if recommendations:
            report_lines.append("### 💭 Complexity Recommendations")
            for i, rec in enumerate(recommendations, 1):
                report_lines.append(f"{i}. {rec}")
        
        return "\n".join(report_lines)
        
    except Exception as e:
        return f"❌ Complexity analysis failed: {str(e)}"


async def validate_code_standards(code: str, language: str = "python") -> str:
    """
    Validate code against language-specific standards and best practices.
    
    Args:
        code: Code to validate against standards
        language: Programming language of the code
        
    Returns:
        Standards validation report
    """
    try:
        # For now, this combines our existing analysis tools
        # In a full implementation, this could include additional standard checks
        
        report_lines = []
        report_lines.append("## 📏 Code Standards Validation")
        report_lines.append("")
        
        if language.lower() == "python":
            # Python-specific standards validation
            report_lines.append("### 🐍 Python Standards (PEP8)")
            
            # Basic checks we can do without additional tools
            lines = code.split('\n')
            issues = []
            
            # Check for common PEP8 violations
            for i, line in enumerate(lines, 1):
                if len(line) > 88:  # PEP8 line length
                    issues.append(f"Line {i}: Line too long ({len(line)} > 88 characters)")
                
                if line.endswith(' '):  # Trailing whitespace
                    issues.append(f"Line {i}: Trailing whitespace")
                
                if '  ' in line and not line.strip().startswith('#'):  # Multiple spaces
                    if not ('"""' in line or "'''" in line):  # Ignore docstrings
                        issues.append(f"Line {i}: Multiple consecutive spaces")
            
            if issues:
                report_lines.append("**Standards Issues Found:**")
                for issue in issues[:5]:
                    report_lines.append(f"- {issue}")
            else:
                report_lines.append("✅ **No major standards violations detected**")
            
            report_lines.append("")
            report_lines.append("**Standards Checked:**")
            report_lines.append("- Line length limits (88 characters)")
            report_lines.append("- Trailing whitespace")
            report_lines.append("- Proper spacing")
            
        else:
            report_lines.append(f"⚠️ Standards validation for {language} not yet implemented")
            report_lines.append("Consider using language-specific linters:")
            
            if language.lower() == "javascript":
                report_lines.append("- ESLint for JavaScript")
                report_lines.append("- Prettier for formatting")
            elif language.lower() == "java":
                report_lines.append("- Checkstyle for Java")
                report_lines.append("- SpotBugs for bug detection")
        
        return "\n".join(report_lines)
        
    except Exception as e:
        return f"❌ Standards validation failed: {str(e)}"


def create_code_reviewer_agent(model_client: ChatCompletionClient) -> AssistantAgent:
    """
    Create and configure the Code Quality Analyzer Agent.
    
    This function creates a specialized AssistantAgent for comprehensive code
    quality analysis following the pattern from examples/app_agent.py.
    
    Args:
        model_client: ChatCompletionClient for the agent
        
    Returns:
        Configured AssistantAgent for code quality analysis
    """
    # Create the agent with comprehensive analysis tools
    agent = AssistantAgent(
        name="code_reviewer",
        model_client=model_client,
        tools=[
            analyze_code_quality_comprehensive,
            check_security_vulnerabilities,
            measure_code_complexity,
            validate_code_standards
        ],
        system_message=CODE_REVIEWER_PROMPT,
        model_client_stream=True,  # Enable streaming responses
        description="Expert code quality analyzer with comprehensive analysis capabilities"
    )
    
    return agent


# Utility functions for code review
def calculate_quality_score(metrics: Dict[str, Any]) -> float:
    """
    Calculate overall quality score from various metrics.
    
    Args:
        metrics: Dictionary containing quality metrics
        
    Returns:
        Overall quality score (0-10)
    """
    try:
        # Extract metrics with defaults
        complexity_score = metrics.get("complexity_score", 5.0)
        maintainability = metrics.get("maintainability_index", 70.0)
        security_score = metrics.get("security_score", 10.0)
        style_score = metrics.get("style_score", 10.0)
        
        # Normalize scores to 0-10 scale
        normalized_maintainability = maintainability / 10.0
        normalized_complexity = max(0.0, 10.0 - complexity_score)  # Lower complexity is better
        
        # Weighted average
        weights = {
            "maintainability": 0.3,
            "security": 0.3,
            "style": 0.2,
            "complexity": 0.2
        }
        
        overall_score = (
            normalized_maintainability * weights["maintainability"] +
            security_score * weights["security"] +
            style_score * weights["style"] +
            normalized_complexity * weights["complexity"]
        )
        
        return min(10.0, max(0.0, overall_score))
        
    except Exception:
        return 0.0


def prioritize_issues(issues: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """
    Prioritize issues by severity and impact.
    
    Args:
        issues: List of issue dictionaries
        
    Returns:
        Sorted list of issues by priority
    """
    # Priority mapping
    priority_map = {
        "error": 1,
        "security": 2,
        "warning": 3,
        "style": 4,
        "info": 5
    }
    
    def get_priority(issue):
        issue_type = issue.get("type", "info").lower()
        return priority_map.get(issue_type, 5)
    
    return sorted(issues, key=get_priority)