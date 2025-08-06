"""
Pydantic models for code optimization results.

This module defines the data structures for code optimization results
including before/after comparisons and improvement metrics.
"""

from pydantic import BaseModel, Field
from typing import List, Dict, Any, Optional
from datetime import datetime
from .analysis_result import QualityMetrics


class OptimizationChange(BaseModel):
    """
    Model for individual optimization changes made to code.
    """
    
    change_type: str = Field(
        ...,
        description="Type of change made (e.g., 'style_fix', 'security_fix', 'refactor')"
    )
    
    description: str = Field(
        ...,
        description="Description of the change made"
    )
    
    line_number: Optional[int] = Field(
        None,
        description="Line number where change was made (if applicable)"
    )
    
    before_snippet: Optional[str] = Field(
        None,
        description="Code snippet before the change"
    )
    
    after_snippet: Optional[str] = Field(
        None,
        description="Code snippet after the change"
    )
    
    impact_score: float = Field(
        default=1.0,
        ge=0.0,
        le=10.0,
        description="Impact score of this change (0-10, higher is more impactful)"
    )
    
    category: str = Field(
        default="improvement",
        description="Category of change (fix, improvement, refactor, optimization)"
    )


class OptimizationMetrics(BaseModel):
    """
    Metrics comparing code before and after optimization.
    """
    
    before_metrics: QualityMetrics = Field(
        ...,
        description="Quality metrics before optimization"
    )
    
    after_metrics: QualityMetrics = Field(
        ...,
        description="Quality metrics after optimization"
    )
    
    improvement_percentage: float = Field(
        default=0.0,
        description="Overall improvement percentage"
    )
    
    complexity_improvement: float = Field(
        default=0.0,
        description="Improvement in complexity score"
    )
    
    maintainability_improvement: float = Field(
        default=0.0,
        description="Improvement in maintainability index"
    )
    
    security_improvement: float = Field(
        default=0.0,
        description="Improvement in security score"
    )
    
    style_improvement: float = Field(
        default=0.0,
        description="Improvement in style score"
    )
    
    def calculate_improvements(self) -> None:
        """Calculate improvement metrics based on before/after metrics."""
        
        # Calculate individual improvements
        self.complexity_improvement = (
            self.before_metrics.complexity_score - self.after_metrics.complexity_score
        )  # Lower complexity is better, so positive improvement means reduction
        
        self.maintainability_improvement = (
            self.after_metrics.maintainability_index - self.before_metrics.maintainability_index
        )
        
        self.security_improvement = (
            self.after_metrics.security_score - self.before_metrics.security_score
        )
        
        self.style_improvement = (
            self.after_metrics.style_score - self.before_metrics.style_score
        )
        
        # Calculate overall improvement percentage
        before_overall = self.before_metrics.get_overall_score()
        after_overall = self.after_metrics.get_overall_score()
        
        if before_overall > 0:
            self.improvement_percentage = ((after_overall - before_overall) / before_overall) * 100
        else:
            self.improvement_percentage = 0.0 if after_overall == 0 else 100.0
    
    def get_improvement_summary(self) -> Dict[str, str]:
        """
        Get a human-readable summary of improvements.
        
        Returns:
            Dictionary with improvement summaries by category
        """
        summary = {}
        
        if abs(self.complexity_improvement) >= 0.1:
            direction = "reduced" if self.complexity_improvement > 0 else "increased"
            summary["complexity"] = f"Complexity {direction} by {abs(self.complexity_improvement):.1f}"
        
        if abs(self.maintainability_improvement) >= 1.0:
            direction = "improved" if self.maintainability_improvement > 0 else "decreased"
            summary["maintainability"] = f"Maintainability {direction} by {abs(self.maintainability_improvement):.1f}%"
        
        if abs(self.security_improvement) >= 0.1:
            direction = "improved" if self.security_improvement > 0 else "decreased"
            summary["security"] = f"Security {direction} by {abs(self.security_improvement):.1f}"
        
        if abs(self.style_improvement) >= 0.1:
            direction = "improved" if self.style_improvement > 0 else "decreased"
            summary["style"] = f"Style {direction} by {abs(self.style_improvement):.1f}"
        
        return summary


class OptimizationResult(BaseModel):
    """
    Comprehensive code optimization result model.
    
    This model contains the complete optimization results including
    before/after code, changes made, and improvement metrics.
    """
    
    original_code: str = Field(
        ...,
        description="Original code before optimization"
    )
    
    optimized_code: str = Field(
        ...,
        description="Optimized code after improvements"
    )
    
    changes_made: List[OptimizationChange] = Field(
        default_factory=list,
        description="List of specific changes made during optimization"
    )
    
    improvement_metrics: OptimizationMetrics = Field(
        ...,
        description="Metrics comparing before and after optimization"
    )
    
    optimization_timestamp: datetime = Field(
        default_factory=datetime.now,
        description="Timestamp when optimization was performed"
    )
    
    optimization_duration: float = Field(
        default=0.0,
        ge=0.0,
        description="Time taken for optimization in seconds"
    )
    
    success: bool = Field(
        default=True,
        description="Whether optimization completed successfully"
    )
    
    warnings: List[str] = Field(
        default_factory=list,
        description="Warnings generated during optimization"
    )
    
    errors: List[str] = Field(
        default_factory=list,
        description="Errors encountered during optimization"
    )
    
    tools_used: List[str] = Field(
        default_factory=list,
        description="List of optimization tools used"
    )
    
    language: str = Field(
        default="python",
        description="Programming language of the optimized code"
    )
    
    class Config:
        """Pydantic model configuration."""
        
        json_schema_extra = {
            "example": {
                "original_code": "def factorial(n):\n  if n<=1:\n    return 1\n  return n*factorial(n-1)",
                "optimized_code": "def factorial(n: int) -> int:\n    \"\"\"Calculate factorial of n recursively.\"\"\"\n    if n <= 1:\n        return 1\n    return n * factorial(n - 1)",
                "changes_made": [
                    {
                        "change_type": "style_fix",
                        "description": "Added type hints and docstring",
                        "line_number": 1,
                        "impact_score": 3.0,
                        "category": "improvement"
                    }
                ],
                "success": True,
                "tools_used": ["black", "isort", "pylint"]
            }
        }
    
    def get_optimization_summary(self) -> str:
        """
        Generate a concise summary of the optimization results.
        
        Returns:
            Formatted string summary of the optimization
        """
        status = "SUCCESS" if self.success else "FAILED"
        change_count = len(self.changes_made)
        improvement_pct = self.improvement_metrics.improvement_percentage
        
        summary_parts = [
            f"Status: {status}",
            f"Changes: {change_count}",
            f"Improvement: {improvement_pct:+.1f}%"
        ]
        
        if self.optimization_duration > 0:
            summary_parts.append(f"Duration: {self.optimization_duration:.2f}s")
        
        return " | ".join(summary_parts)
    
    def was_significantly_improved(self, threshold: float = 5.0) -> bool:
        """
        Check if the code was significantly improved by optimization.
        
        Args:
            threshold: Minimum improvement percentage to consider significant
            
        Returns:
            True if improvement is significant
        """
        return (
            self.success and
            self.improvement_metrics.improvement_percentage >= threshold and
            len(self.changes_made) > 0
        )
    
    def get_change_summary_by_category(self) -> Dict[str, int]:
        """
        Get a summary of changes made by category.
        
        Returns:
            Dictionary with change counts by category
        """
        summary = {}
        for change in self.changes_made:
            category = change.category
            summary[category] = summary.get(category, 0) + 1
        return summary
    
    def get_most_impactful_changes(self, limit: int = 3) -> List[OptimizationChange]:
        """
        Get the most impactful changes made during optimization.
        
        Args:
            limit: Maximum number of changes to return
            
        Returns:
            List of most impactful changes, sorted by impact score
        """
        sorted_changes = sorted(
            self.changes_made,
            key=lambda x: x.impact_score,
            reverse=True
        )
        return sorted_changes[:limit]
    
    def has_critical_fixes(self) -> bool:
        """
        Check if any critical fixes were applied during optimization.
        
        Returns:
            True if critical fixes were applied
        """
        critical_types = {"security_fix", "syntax_fix", "error_fix"}
        return any(
            change.change_type in critical_types or change.impact_score >= 8.0
            for change in self.changes_made
        )