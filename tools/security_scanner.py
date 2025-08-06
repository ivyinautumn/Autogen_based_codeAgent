"""
Security vulnerability detection using bandit and custom pattern checks.

This module provides comprehensive security analysis for code,
including vulnerability detection and security best practices validation.
"""

import asyncio
import json
import re
import tempfile
import os
from typing import Dict, Any, List, Optional, Set
from pathlib import Path

from config.settings import settings


class SecurityIssue:
    """Container for security vulnerability information."""
    
    def __init__(self, issue_type: str, severity: str, confidence: str, 
                 message: str, line_number: int = 0, test_id: str = ""):
        self.issue_type = issue_type
        self.severity = severity.lower()
        self.confidence = confidence.lower()
        self.message = message
        self.line_number = line_number
        self.test_id = test_id
        self.source = "bandit"


class CustomSecurityPattern:
    """Custom security pattern for additional checks."""
    
    def __init__(self, pattern: str, message: str, severity: str = "medium"):
        self.pattern = re.compile(pattern, re.IGNORECASE)
        self.message = message
        self.severity = severity


# Custom security patterns for additional checks
CUSTOM_SECURITY_PATTERNS = [
    CustomSecurityPattern(
        r"password\s*=\s*['\"][^'\"]*['\"]",
        "Hardcoded password detected",
        "high"
    ),
    CustomSecurityPattern(
        r"api_key\s*=\s*['\"][^'\"]*['\"]", 
        "Hardcoded API key detected",
        "high"
    ),
    CustomSecurityPattern(
        r"secret\s*=\s*['\"][^'\"]*['\"]",
        "Hardcoded secret detected", 
        "high"
    ),
    CustomSecurityPattern(
        r"token\s*=\s*['\"][^'\"]*['\"]",
        "Hardcoded token detected",
        "high"
    ),
    CustomSecurityPattern(
        r"eval\s*\(",
        "Use of eval() function - potential code injection risk",
        "high"
    ),
    CustomSecurityPattern(
        r"exec\s*\(",
        "Use of exec() function - potential code injection risk",
        "high"
    ),
    CustomSecurityPattern(
        r"input\s*\(",
        "Use of input() function in Python 2 - potential security risk",
        "medium"
    ),
    CustomSecurityPattern(
        r"pickle\.loads?\s*\(",
        "Use of pickle.load/loads - potential arbitrary code execution",
        "medium"
    ),
    CustomSecurityPattern(
        r"subprocess\.call\s*\([^)]*shell\s*=\s*True",
        "Subprocess call with shell=True - potential command injection",
        "high"
    ),
    CustomSecurityPattern(
        r"os\.system\s*\(",
        "Use of os.system() - potential command injection",
        "high"
    ),
    CustomSecurityPattern(
        r"__import__\s*\(",
        "Dynamic import using __import__ - potential security risk",
        "medium"
    ),
    CustomSecurityPattern(
        r"open\s*\([^)]*['\"]w['\"]",
        "File opened in write mode - ensure proper permissions",
        "low"
    )
]


# Known false positive patterns to filter out
FALSE_POSITIVE_PATTERNS = [
    r"assert_.*",  # Test assertions
    r"test_.*",    # Test functions
    r"mock.*",     # Mock objects in tests
    r"#.*TODO",    # TODO comments
    r"#.*FIXME",   # FIXME comments
]


async def run_bandit_security_scan(file_path: str) -> Dict[str, Any]:
    """
    Run bandit security scanner on code file.
    
    Args:
        file_path: Path to the Python file to analyze
        
    Returns:
        Dict containing bandit security analysis results
    """
    try:
        # Build bandit command
        cmd = ["python", "-m", "bandit", "-f", "json", "-q"]
        
        # Add confidence level filter
        confidence_level = getattr(settings, 'security_confidence_level', 'medium')
        if confidence_level in ['low', 'medium', 'high']:
            cmd.extend(["-i", confidence_level])
        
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
        results = {
            "results": [],
            "metrics": {},
            "errors": []
        }
        
        if stdout:
            try:
                bandit_output = json.loads(stdout.decode())
                results["results"] = bandit_output.get("results", [])
                results["metrics"] = bandit_output.get("metrics", {})
                
            except json.JSONDecodeError as e:
                results["errors"].append(f"Failed to parse bandit output: {str(e)}")
        
        if stderr:
            stderr_text = stderr.decode().strip()
            if stderr_text and "No issues identified" not in stderr_text:
                results["errors"].append(f"Bandit stderr: {stderr_text}")
        
        return results
        
    except Exception as e:
        return {
            "results": [],
            "metrics": {},
            "errors": [f"Bandit execution failed: {str(e)}"]
        }


def run_custom_security_patterns(code: str) -> List[SecurityIssue]:
    """
    Run custom security pattern checks on code.
    
    Args:
        code: Source code to analyze
        
    Returns:
        List of SecurityIssue objects found by custom patterns
    """
    issues = []
    lines = code.split('\n')
    
    for line_num, line in enumerate(lines, 1):
        # Skip comments and empty lines
        stripped_line = line.strip()
        if not stripped_line or stripped_line.startswith('#'):
            continue
        
        # Check against custom security patterns
        for pattern in CUSTOM_SECURITY_PATTERNS:
            if pattern.pattern.search(line):
                # Check if this is a known false positive
                is_false_positive = any(
                    re.search(fp_pattern, line, re.IGNORECASE) 
                    for fp_pattern in FALSE_POSITIVE_PATTERNS
                )
                
                if not is_false_positive:
                    issue = SecurityIssue(
                        issue_type="custom_pattern",
                        severity=pattern.severity,
                        confidence="medium",
                        message=pattern.message,
                        line_number=line_num,
                        test_id="custom"
                    )
                    issue.source = "custom"
                    issues.append(issue)
    
    return issues


def filter_false_positives(issues: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """
    Filter out known false positives from security issues.
    
    Args:
        issues: List of security issues from bandit
        
    Returns:
        Filtered list of security issues
    """
    filtered_issues = []
    
    for issue in issues:
        # Get the code snippet or test name
        test_name = issue.get("test_name", "").lower()
        issue_text = issue.get("issue_text", "").lower()
        
        # Check against false positive patterns
        is_false_positive = False
        
        # Common false positives in bandit
        false_positive_tests = {
            "b101",  # assert_used - often acceptable in tests
            "b601",  # paramiko_calls - may be intentional
            "b602",  # subprocess_popen_with_shell_equals_true - context dependent
        }
        
        test_id = issue.get("test_id", "")
        if test_id in false_positive_tests:
            # Additional context checking for these tests
            if "test" in test_name or "mock" in issue_text:
                is_false_positive = True
        
        # Skip hardcoded password checks if they're in test files or comments
        if "password" in test_name and ("test" in issue_text or "example" in issue_text):
            is_false_positive = True
        
        # Check custom false positive patterns
        for fp_pattern in FALSE_POSITIVE_PATTERNS:
            if re.search(fp_pattern, issue_text, re.IGNORECASE):
                is_false_positive = True
                break
        
        if not is_false_positive:
            filtered_issues.append(issue)
    
    return filtered_issues


async def scan_security_vulnerabilities(code: str, language: str = "python") -> Dict[str, Any]:
    """
    Comprehensive security vulnerability scanning.
    
    Args:
        code: Source code to analyze
        language: Programming language (currently supports 'python')
        
    Returns:
        Dict containing comprehensive security analysis results
    """
    if language.lower() != "python":
        return {
            "supported": False,
            "message": f"Language '{language}' is not yet supported for security scanning"
        }
    
    # Create temporary file for bandit analysis
    with tempfile.NamedTemporaryFile(mode='w', suffix='.py', delete=False) as f:
        f.write(code)
        temp_path = f.name
    
    try:
        # Run bandit security scan
        bandit_results = await run_bandit_security_scan(temp_path)
        
        # Run custom security pattern checks
        custom_issues = run_custom_security_patterns(code)
        
        # Process bandit results
        bandit_issues = bandit_results.get("results", [])
        filtered_bandit_issues = filter_false_positives(bandit_issues)
        
        # Convert bandit issues to SecurityIssue objects
        security_issues = []
        for issue in filtered_bandit_issues:
            security_issue = SecurityIssue(
                issue_type=issue.get("test_name", "unknown"),
                severity=issue.get("issue_severity", "medium").lower(),
                confidence=issue.get("issue_confidence", "medium").lower(),
                message=issue.get("issue_text", "Security issue detected"),
                line_number=issue.get("line_number", 0),
                test_id=issue.get("test_id", "")
            )
            security_issues.append(security_issue)
        
        # Add custom issues
        security_issues.extend(custom_issues)
        
        # Categorize issues by severity
        high_severity = [issue for issue in security_issues if issue.severity == "high"]
        medium_severity = [issue for issue in security_issues if issue.severity == "medium"]
        low_severity = [issue for issue in security_issues if issue.severity == "low"]
        
        # Calculate security score (0-10, higher is better)
        security_score = calculate_security_score(high_severity, medium_severity, low_severity)
        
        # Generate recommendations
        recommendations = generate_security_recommendations(security_issues)
        
        return {
            "code": code,
            "language": language,
            "bandit_metrics": bandit_results.get("metrics", {}),
            "total_issues": len(security_issues),
            "issues_by_severity": {
                "high": len(high_severity),
                "medium": len(medium_severity), 
                "low": len(low_severity)
            },
            "issues": {
                "high_severity": [format_security_issue(issue) for issue in high_severity[:3]],
                "medium_severity": [format_security_issue(issue) for issue in medium_severity[:3]],
                "low_severity": [format_security_issue(issue) for issue in low_severity[:3]]
            },
            "security_score": security_score,
            "passed": len(high_severity) == 0 and len(medium_severity) <= 2,
            "recommendations": recommendations,
            "scan_errors": bandit_results.get("errors", [])
        }
        
    finally:
        # Clean up temporary file
        if os.path.exists(temp_path):
            os.unlink(temp_path)


def calculate_security_score(high_issues: List[SecurityIssue], 
                           medium_issues: List[SecurityIssue], 
                           low_issues: List[SecurityIssue]) -> float:
    """
    Calculate security score based on issue severity and count.
    
    Args:
        high_issues: List of high severity issues
        medium_issues: List of medium severity issues  
        low_issues: List of low severity issues
        
    Returns:
        Security score (0-10, higher is better)
    """
    base_score = 10.0
    
    # Deduct points based on severity
    high_penalty = len(high_issues) * 3.0
    medium_penalty = len(medium_issues) * 1.5
    low_penalty = len(low_issues) * 0.5
    
    total_penalty = high_penalty + medium_penalty + low_penalty
    
    return max(0.0, base_score - total_penalty)


def format_security_issue(issue: SecurityIssue) -> Dict[str, Any]:
    """
    Format SecurityIssue object for output.
    
    Args:
        issue: SecurityIssue object
        
    Returns:
        Dict representation of security issue
    """
    return {
        "type": issue.issue_type,
        "severity": issue.severity,
        "confidence": issue.confidence,
        "message": issue.message,
        "line": issue.line_number,
        "test_id": issue.test_id,
        "source": issue.source
    }


def generate_security_recommendations(issues: List[SecurityIssue]) -> List[str]:
    """
    Generate security improvement recommendations.
    
    Args:
        issues: List of SecurityIssue objects
        
    Returns:
        List of security recommendations
    """
    recommendations = []
    
    # Count issues by type
    issue_types = {}
    for issue in issues:
        issue_types[issue.issue_type] = issue_types.get(issue.issue_type, 0) + 1
    
    # Generate specific recommendations
    if any(issue.severity == "high" for issue in issues):
        recommendations.append("CRITICAL: Fix high severity security vulnerabilities immediately")
    
    if "hardcoded" in str([issue.message for issue in issues]).lower():
        recommendations.append("Remove hardcoded credentials and use environment variables or secure configuration")
    
    if any("injection" in issue.message.lower() for issue in issues):
        recommendations.append("Implement proper input validation and sanitization to prevent injection attacks")
    
    if any("eval" in issue.issue_type.lower() or "exec" in issue.issue_type.lower() for issue in issues):
        recommendations.append("Avoid using eval() and exec() functions with user input")
    
    if any("subprocess" in issue.message.lower() for issue in issues):
        recommendations.append("Use subprocess.run() with shell=False and validate all inputs")
    
    if any("pickle" in issue.message.lower() for issue in issues):
        recommendations.append("Consider using safer serialization formats like JSON instead of pickle")
    
    # General recommendations
    if issues:
        recommendations.append("Implement comprehensive input validation throughout the application")
        recommendations.append("Regular security audits and dependency updates are recommended")
        recommendations.append("Consider using static analysis tools in CI/CD pipeline")
    
    return recommendations