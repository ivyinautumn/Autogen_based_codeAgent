"""
Code Generator Agent implementation.

This module implements the specialized code generation agent with
self-validation tools and multi-language generation capabilities.
"""

import ast
import asyncio
from typing import Any, Dict
from autogen_agentchat.agents import AssistantAgent
from autogen_core.models import ChatCompletionClient

from tools.code_analysis import analyze_code_quality
from tools.complexity_analyzer import analyze_complexity
from tools.security_scanner import scan_security_vulnerabilities
from prompts.code_generator_prompts import CODE_GENERATOR_PROMPT
from models.code_request import CodeRequest
from models.analysis_result import AnalysisResult, QualityMetrics
from config.settings import settings


async def validate_generated_code(code: str, language: str = "python") -> str:
    """
    Validate generated code using basic syntax and structure checks.
    
    This tool performs lightweight validation to avoid complex tool dependencies
    and potential Windows environment issues.
    
    Args:
        code: Generated code to validate
        language: Programming language of the code
        
    Returns:
        Validation results and recommendations
    """
    try:
        validation_summary = []
        
        if language.lower() == "python":
            # Basic Python validation using AST
            syntax_valid = True
            syntax_error_msg = ""
            
            try:
                ast.parse(code)
                validation_summary.append("✅ Python 语法检查通过")
            except SyntaxError as e:
                syntax_valid = False
                syntax_error_msg = f"语法错误: {e.msg} (第{e.lineno}行)"
                validation_summary.append(f"❌ {syntax_error_msg}")
            
            # Basic structure checks
            lines = code.split('\n')
            has_docstring = '"""' in code or "'''" in code
            has_comments = any(line.strip().startswith('#') for line in lines)
            function_count = code.count('def ')
            class_count = code.count('class ')
            
            validation_summary.append(f"📊 代码结构分析:")
            validation_summary.append(f"  • 函数数量: {function_count}")
            validation_summary.append(f"  • 类数量: {class_count}")
            validation_summary.append(f"  • 包含文档字符串: {'是' if has_docstring else '否'}")
            validation_summary.append(f"  • 包含注释: {'是' if has_comments else '否'}")
            
            # Basic quality assessment
            if syntax_valid:
                if has_docstring and (function_count > 0 or class_count > 0):
                    validation_summary.append("✅ 代码质量评估: 优秀")
                    validation_summary.append("  - 语法正确，结构清晰，包含文档")
                elif function_count > 0 or class_count > 0:
                    validation_summary.append("✅ 代码质量评估: 良好")
                    validation_summary.append("  - 语法正确，建议添加更多文档")
                else:
                    validation_summary.append("✅ 代码质量评估: 可接受")
                    validation_summary.append("  - 基本语法正确")
            else:
                validation_summary.append("❌ 代码质量评估: 需要修复")
                validation_summary.append(f"  - {syntax_error_msg}")
        
        else:
            validation_summary.append(f"⚠️ {language} 语言验证功能暂未实现")
            validation_summary.append("✅ 代码已生成，建议手动检查语法")
        
        return "\n".join(validation_summary)
        
    except Exception as e:
        return f"❌ 验证过程出错: {str(e)}"


async def check_syntax_validity(code: str, language: str = "python") -> str:
    """
    Check syntax validity of generated code.
    
    Args:
        code: Code to check for syntax errors
        language: Programming language of the code
        
    Returns:
        Syntax validation results
    """
    try:
        if language.lower() == "python":
            # Use Python AST to check syntax
            try:
                ast.parse(code)
                return "✅ Python 语法检查通过"
            except SyntaxError as e:
                return f"❌ Python 语法错误: {e.msg} (第{e.lineno}行)"
        elif language.lower() in ["javascript", "typescript"]:
            # For JS/TS, we would need additional tools
            return f"⚠️ {language} 语法检查功能暂未实现"
        else:
            return f"⚠️ {language} 语法检查暂不支持"
            
    except Exception as e:
        return f"❌ 语法检查失败: {str(e)}"


async def analyze_code_complexity(code: str, language: str = "python") -> str:
    """
    Analyze basic complexity metrics of generated code.
    
    Args:
        code: Code to analyze for complexity
        language: Programming language of the code
        
    Returns:
        Basic complexity analysis results
    """
    try:
        if language.lower() != "python":
            return f"⚠️ {language} 复杂度分析功能暂未实现"
        
        # Basic complexity metrics using simple analysis
        lines = code.split('\n')
        code_lines = [line for line in lines if line.strip() and not line.strip().startswith('#')]
        
        function_count = code.count('def ')
        class_count = code.count('class ')
        loop_count = code.count('for ') + code.count('while ')
        condition_count = code.count('if ') + code.count('elif ')
        
        # Simple nesting depth calculation
        max_indent = 0
        for line in lines:
            if line.strip():
                indent = (len(line) - len(line.lstrip())) // 4  # Assuming 4-space indents
                max_indent = max(max_indent, indent)
        
        results = []
        results.append("📊 代码复杂度分析:")
        results.append(f"  • 代码行数: {len(code_lines)}")
        results.append(f"  • 函数数量: {function_count}")
        results.append(f"  • 类数量: {class_count}")
        results.append(f"  • 循环结构: {loop_count}")
        results.append(f"  • 条件分支: {condition_count}")
        results.append(f"  • 最大嵌套深度: {max_indent}")
        
        # Simple complexity assessment
        complexity_score = 10.0
        if len(code_lines) > 50:
            complexity_score -= 1
        if function_count == 0 and len(code_lines) > 10:
            complexity_score -= 2
        if max_indent > 3:
            complexity_score -= 2
        if loop_count + condition_count > 5:
            complexity_score -= 1
        
        complexity_score = max(0, complexity_score)
        
        if complexity_score >= 8:
            results.append("✅ 复杂度评估: 优秀 - 代码结构清晰")
        elif complexity_score >= 6:
            results.append("✅ 复杂度评估: 良好 - 结构合理")
        elif complexity_score >= 4:
            results.append("⚠️ 复杂度评估: 可接受 - 可以考虑优化")
        else:
            results.append("❌ 复杂度评估: 较高 - 建议重构")
        
        return "\n".join(results)
        
    except Exception as e:
        return f"❌ 复杂度分析出错: {str(e)}"


async def security_scan_code(code: str, language: str = "python") -> str:
    """
    Perform basic security vulnerability scan on generated code.
    
    Args:
        code: Code to scan for security issues
        language: Programming language of the code
        
    Returns:
        Basic security scan results
    """
    try:
        if language.lower() != "python":
            return f"⚠️ {language} 安全扫描功能暂未实现"
        
        # Basic security pattern detection
        security_issues = []
        
        # Check for dangerous functions
        dangerous_patterns = [
            ('eval(', '使用 eval() 函数可能导致代码注入'),
            ('exec(', '使用 exec() 函数可能导致代码注入'),
            ('os.system(', '使用 os.system() 可能导致命令注入'),
            ('subprocess.call(', '使用 subprocess 时需要验证输入'),
            ('open(', '文件操作需要验证文件路径'),
            ('pickle.loads(', '使用 pickle 反序列化不可信数据有风险'),
        ]
        
        for pattern, message in dangerous_patterns:
            if pattern in code:
                security_issues.append(message)
        
        # Check for hardcoded credentials patterns
        import re
        credential_patterns = [
            (r'password\s*=\s*["\'][^"\']+["\']', '避免硬编码密码'),
            (r'api_key\s*=\s*["\'][^"\']+["\']', '避免硬编码API密钥'),
            (r'secret\s*=\s*["\'][^"\']+["\']', '避免硬编码密钥'),
        ]
        
        for pattern, message in credential_patterns:
            if re.search(pattern, code, re.IGNORECASE):
                security_issues.append(message)
        
        results = []
        results.append("🔒 基础安全扫描:")
        
        if not security_issues:
            results.append("✅ 安全扫描通过 - 未发现明显安全问题")
            results.append("  • 没有检测到危险函数调用")
            results.append("  • 没有发现硬编码凭据")
        else:
            results.append(f"⚠️ 发现 {len(security_issues)} 个潜在安全问题:")
            for i, issue in enumerate(security_issues, 1):
                results.append(f"  {i}. {issue}")
            results.append("")
            results.append("建议:")
            results.append("  • 验证所有用户输入")
            results.append("  • 使用环境变量存储敏感信息")
            results.append("  • 避免使用危险的动态执行函数")
        
        return "\n".join(results)
        
    except Exception as e:
        return f"❌ 安全扫描出错: {str(e)}"


def create_code_generator_agent(model_client: ChatCompletionClient) -> AssistantAgent:
    """
    Create and configure the Code Generator Agent.
    
    This function creates a specialized AssistantAgent for code generation
    following the pattern from examples/app_agent.py but with code-specific tools.
    
    Args:
        model_client: ChatCompletionClient for the agent
        
    Returns:
        Configured AssistantAgent for code generation
    """
    # Create the agent with specialized tools
    agent = AssistantAgent(
        name="code_generator",
        model_client=model_client,
        tools=[
            validate_generated_code,
            check_syntax_validity,
            analyze_code_complexity,
            security_scan_code
        ],
        system_message=CODE_GENERATOR_PROMPT,
        model_client_stream=True,  # Enable streaming responses
        reflect_on_tool_use=False,  # Disable tool use reflection to prevent duplicate execution
        description="Expert code generation agent with self-validation capabilities"
    )
    
    return agent


# Additional utility functions for code generation
def validate_code_request(request: Dict[str, Any]) -> bool:
    """
    Validate a code generation request.
    
    Args:
        request: Code generation request dictionary
        
    Returns:
        True if request is valid
    """
    try:
        # Try to create a CodeRequest model to validate
        CodeRequest(**request)
        return True
    except Exception:
        return False


def format_code_response(code: str, language: str, validation_result: str) -> str:
    """
    Format a code generation response with validation results.
    
    Args:
        code: Generated code
        language: Programming language
        validation_result: Results from code validation
        
    Returns:
        Formatted response string
    """
    response_parts = [
        f"## Generated {language.title()} Code",
        "```" + language,
        code.strip(),
        "```",
        "",
        "## Validation Results",
        validation_result
    ]
    
    return "\n".join(response_parts)