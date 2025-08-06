"""
Pydantic models for code analysis results.

This module defines the data structures for code quality analysis results
from various analysis tools including complexity, security, and style metrics.
"""

from pydantic import BaseModel, Field
from typing import List, Dict, Any, Optional
from datetime import datetime


class QualityMetrics(BaseModel):
    """
    Quality metrics container for code analysis results.
    
    This model provides standardized metrics for code quality assessment
    across different analysis tools.
    """
    
    complexity_score: float = Field(
        default=0.0, 
        ge=0.0, 
        le=10.0,
        description="Cyclomatic complexity score (0-10, lower is better)"
    )
    
    maintainability_index: float = Field(
        default=0.0, 
        ge=0.0, 
        le=100.0,
        description="Maintainability index (0-100, higher is better)"
    )
    
    security_score: float = Field(
        default=10.0,
        ge=0.0,
        le=10.0,
        description="Security score (0-10, higher is better)"
    )
    
    style_score: float = Field(
        default=10.0,
        ge=0.0, 
        le=10.0,
        description="Code style score (0-10, higher is better)"
    )
    
    security_issues: List[str] = Field(
        default_factory=list,
        description="List of security issues found"
    )
    
    style_violations: List[str] = Field(
        default_factory=list,
        description="List of style violations found"
    )
    
    syntax_errors: List[str] = Field(
        default_factory=list,
        description="List of syntax errors found"
    )
    
    complexity_details: Dict[str, Any] = Field(
        default_factory=dict,
        description="Detailed complexity analysis results"
    )
    
    lines_of_code: int = Field(
        default=0,
        ge=0,
        description="Total lines of code"
    )
    
    logical_lines: int = Field(
        default=0,
        ge=0,
        description="Logical lines of code"
    )
    
    comment_ratio: float = Field(
        default=0.0,
        ge=0.0,
        le=1.0,
        description="Ratio of comments to code lines"
    )
    
    def get_overall_score(self) -> float:
        """
        Calculate overall quality score based on all metrics.
        
        Returns:
            Overall quality score (0-10, higher is better)
        """
        # Weighted average of different quality aspects
        weights = {
            'maintainability': 0.3,
            'security': 0.3,
            'style': 0.2,
            'complexity': 0.2
        }
        
        # Convert maintainability index to 0-10 scale
        maintainability_10 = self.maintainability_index / 10.0
        
        # Convert complexity score (lower is better) to 0-10 scale (higher is better)
        complexity_10 = max(0.0, 10.0 - self.complexity_score)
        
        overall = (
            maintainability_10 * weights['maintainability'] +
            self.security_score * weights['security'] +
            self.style_score * weights['style'] +
            complexity_10 * weights['complexity']
        )
        
        return min(10.0, max(0.0, overall))
    
    def has_critical_issues(self) -> bool:
        """
        Check if there are critical issues that must be addressed.
        
        Returns:
            True if critical issues are present
        """
        return (
            len(self.syntax_errors) > 0 or
            len(self.security_issues) > 0 or
            self.security_score < 5.0 or
            self.maintainability_index < 50.0
        )
    
    def get_issue_summary(self) -> Dict[str, int]:
        """
        Get a summary of all issues by category.
        
        Returns:
            Dictionary with issue counts by category
        """
        return {
            "syntax_errors": len(self.syntax_errors),
            "security_issues": len(self.security_issues),
            "style_violations": len(self.style_violations),
            "total_issues": len(self.syntax_errors) + len(self.security_issues) + len(self.style_violations)
        }


class AnalysisResult(BaseModel):
    """
    Comprehensive code analysis result model.
    
    This model contains the complete analysis results from multiple tools
    and provides standardized access to quality metrics and recommendations.
    """
    
    code: str = Field(
        ..., 
        description="Analyzed code content"
    )
    
    language: str = Field(
        default="python",
        description="Programming language of the analyzed code"
    )
    
    metrics: QualityMetrics = Field(
        default_factory=QualityMetrics,
        description="Quality metrics from analysis"
    )
    
    passed: bool = Field(
        default=False, 
        description="Whether code passes quality checks"
    )
    
    recommendations: List[str] = Field(
        default_factory=list,
        description="List of improvement recommendations"
    )
    
    analysis_timestamp: datetime = Field(
        default_factory=datetime.now,
        description="Timestamp when analysis was performed"
    )
    
    tool_results: Dict[str, Any] = Field(
        default_factory=dict,
        description="Raw results from individual analysis tools"
    )
    
    analysis_duration: float = Field(
        default=0.0,
        ge=0.0,
        description="Time taken for analysis in seconds"
    )
    
    warnings: List[str] = Field(
        default_factory=list,
        description="Non-critical warnings from analysis"
    )
    
    class Config:
        """Pydantic model configuration."""
        
        json_schema_extra = {
            "example": {
                "code": "def factorial(n):\n    if n <= 1:\n        return 1\n    return n * factorial(n-1)",
                "language": "python",
                "metrics": {
                    "complexity_score": 2.0,
                    "maintainability_index": 85.5,
                    "security_score": 10.0,
                    "style_score": 9.5,
                    "security_issues": [],
                    "style_violations": ["Missing docstring"],
                    "syntax_errors": [],
                    "lines_of_code": 4,
                    "logical_lines": 3,
                    "comment_ratio": 0.0
                },
                "passed": True,
                "recommendations": [
                    "Add comprehensive docstring to the function",
                    "Consider adding type hints for better code clarity"
                ]
            }
        }
    
    def get_analysis_summary(self) -> str:
        """
        Generate a concise summary of the analysis results.
        
        Returns:
            Formatted string summary of the analysis
        """
        overall_score = self.metrics.get_overall_score()
        issue_summary = self.metrics.get_issue_summary()
        
        status = "PASSED" if self.passed else "FAILED"
        
        summary_parts = [
            f"Status: {status}",
            f"Overall Score: {overall_score:.1f}/10",
            f"Issues: {issue_summary['total_issues']}",
            f"Lines: {self.metrics.lines_of_code}"
        ]
        
        if self.metrics.security_issues:
            summary_parts.append(f"Security: {len(self.metrics.security_issues)} issues")
        
        return " | ".join(summary_parts)
    
    def needs_optimization(self) -> bool:
        """
        Determine if the code needs optimization based on analysis results.
        
        Returns:
            True if optimization is recommended
        """
        return (
            not self.passed or
            self.metrics.get_overall_score() < 7.0 or
            self.metrics.has_critical_issues() or
            len(self.recommendations) > 5
        )
    
    def get_priority_issues(self) -> List[str]:
        """
        Get the highest priority issues that should be addressed first.
        
        Returns:
            List of priority issues in order of importance
        """
        priority_issues = []
        
        # Syntax errors are highest priority
        if self.metrics.syntax_errors:
            priority_issues.extend([f"Syntax Error: {error}" for error in self.metrics.syntax_errors[:3]])
        
        # Security issues are second highest priority
        if self.metrics.security_issues:
            priority_issues.extend([f"Security Issue: {issue}" for issue in self.metrics.security_issues[:3]])
        
        # Critical maintainability issues
        if self.metrics.maintainability_index < 50:
            priority_issues.append("Critical: Very low maintainability index")
        
        # High complexity issues
        if self.metrics.complexity_score > 8:
            priority_issues.append("Critical: Very high cyclomatic complexity")
        
        return priority_issues[:5]  # Return top 5 priority issues