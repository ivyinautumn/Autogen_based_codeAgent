"""
Pydantic models for code generation requests.

This module defines the data structures for code generation requests
from users, including language, framework, and requirement specifications.
"""

from pydantic import BaseModel, Field
from typing import List, Optional
from enum import Enum


class ProgrammingLanguage(str, Enum):
    """Supported programming languages for code generation."""
    
    PYTHON = "python"
    JAVASCRIPT = "javascript"
    TYPESCRIPT = "typescript"
    JAVA = "java"
    CSHARP = "csharp"
    GO = "go"


class CodeRequest(BaseModel):
    """
    Model for code generation requests from users.
    
    This model captures all necessary information for the multi-agent system
    to generate appropriate code based on user requirements.
    """
    
    description: str = Field(
        ..., 
        description="Natural language description of required code",
        min_length=10,
        max_length=2000
    )
    
    language: ProgrammingLanguage = Field(
        default=ProgrammingLanguage.PYTHON,
        description="Target programming language for code generation"
    )
    
    framework: Optional[str] = Field(
        None, 
        description="Specific framework or library requirements (e.g., 'Flask', 'React', 'Spring Boot')",
        max_length=100
    )
    
    requirements: List[str] = Field(
        default_factory=list, 
        description="Specific functional requirements and features",
        max_items=20
    )
    
    constraints: List[str] = Field(
        default_factory=list, 
        description="Technical constraints and limitations",
        max_items=10
    )
    
    performance_requirements: Optional[str] = Field(
        None,
        description="Performance requirements (e.g., 'handle 1000 requests/sec')",
        max_length=200
    )
    
    security_requirements: Optional[str] = Field(
        None,
        description="Security requirements and considerations",
        max_length=200
    )
    
    testing_requirements: Optional[str] = Field(
        None,
        description="Testing requirements and coverage expectations",
        max_length=200
    )
    
    documentation_level: str = Field(
        default="standard",
        description="Level of documentation required",
        pattern="^(minimal|standard|comprehensive)$"
    )
    
    code_style: Optional[str] = Field(
        None,
        description="Preferred code style or conventions (e.g., 'PEP8', 'Google', 'Airbnb')",
        max_length=50
    )
    
    class Config:
        """Pydantic model configuration."""
        
        json_schema_extra = {
            "example": {
                "description": "Create a Python function to calculate the factorial of a number recursively with error handling",
                "language": "python",
                "framework": None,
                "requirements": [
                    "Handle positive integers only",
                    "Include comprehensive error handling",
                    "Add input validation",
                    "Return integer result"
                ],
                "constraints": [
                    "Use recursion approach",
                    "Maximum input value of 1000"
                ],
                "performance_requirements": "Should execute in less than 1ms for inputs < 100",
                "security_requirements": "Validate input to prevent stack overflow attacks",
                "testing_requirements": "Include unit tests with edge cases",
                "documentation_level": "comprehensive",
                "code_style": "PEP8"
            }
        }
    
    def get_context_summary(self) -> str:
        """
        Generate a concise summary of the code request for agent context.
        
        Returns:
            Formatted string summary of the request
        """
        summary_parts = [
            f"Language: {self.language.value}",
            f"Description: {self.description[:100]}..." if len(self.description) > 100 else f"Description: {self.description}",
        ]
        
        if self.framework:
            summary_parts.append(f"Framework: {self.framework}")
        
        if self.requirements:
            req_count = len(self.requirements)
            summary_parts.append(f"Requirements: {req_count} specified")
        
        if self.constraints:
            const_count = len(self.constraints)
            summary_parts.append(f"Constraints: {const_count} specified")
        
        return " | ".join(summary_parts)
    
    def is_complex_request(self) -> bool:
        """
        Determine if this is a complex code generation request.
        
        Returns:
            True if the request is considered complex
        """
        complexity_indicators = [
            len(self.requirements) > 5,
            len(self.constraints) > 2,
            self.framework is not None,
            self.performance_requirements is not None,
            self.security_requirements is not None,
            len(self.description) > 500
        ]
        
        return sum(complexity_indicators) >= 3