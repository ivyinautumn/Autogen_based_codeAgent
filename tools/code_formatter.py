"""
Code formatting and style fixing tools.

This module provides code formatting capabilities using black, isort,
and other formatting tools for consistent code style.
"""

import asyncio
import tempfile
import os
from typing import Dict, Any, Optional
from pathlib import Path


async def format_python_code(code: str) -> Dict[str, Any]:
    """
    Format Python code using black and isort.
    
    Args:
        code: Source code to format
        
    Returns:
        Dict containing formatted code and formatting results
    """
    with tempfile.NamedTemporaryFile(mode='w', suffix='.py', delete=False) as f:
        f.write(code)
        temp_path = f.name
    
    try:
        # Run black formatter
        black_process = await asyncio.create_subprocess_exec(
            "python", "-m", "black", "--quiet", temp_path,
            stdout=asyncio.subprocess.PIPE,
            stderr=asyncio.subprocess.PIPE
        )
        black_stdout, black_stderr = await black_process.communicate()
        
        # Run isort for import sorting
        isort_process = await asyncio.create_subprocess_exec(
            "python", "-m", "isort", "--quiet", temp_path,
            stdout=asyncio.subprocess.PIPE,
            stderr=asyncio.subprocess.PIPE
        )
        isort_stdout, isort_stderr = await isort_process.communicate()
        
        # Read the formatted code
        with open(temp_path, 'r') as f:
            formatted_code = f.read()
        
        return {
            "original_code": code,
            "formatted_code": formatted_code,
            "changed": formatted_code != code,
            "black_success": black_process.returncode == 0,
            "isort_success": isort_process.returncode == 0,
            "errors": []
        }
        
    except Exception as e:
        return {
            "original_code": code,
            "formatted_code": code,
            "changed": False,
            "black_success": False,
            "isort_success": False,
            "errors": [f"Formatting failed: {str(e)}"]
        }
    
    finally:
        if os.path.exists(temp_path):
            os.unlink(temp_path)