"""
Specialized agent prompts for AutoGen multi-agent system.

This package provides carefully engineered system messages for each
specialized agent in the code development workflow.
"""

from .code_generator_prompts import CODE_GENERATOR_PROMPT
from .code_reviewer_prompts import CODE_REVIEWER_PROMPT
from .code_optimizer_prompts import CODE_OPTIMIZER_PROMPT

__all__ = [
    "CODE_GENERATOR_PROMPT",
    "CODE_REVIEWER_PROMPT", 
    "CODE_OPTIMIZER_PROMPT"
]