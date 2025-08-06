"""
User Proxy Agent implementation.

This module implements the user proxy agent with Chainlit integration
for approval workflows, user interaction, and session management.
"""

import asyncio
from typing import Any, Dict, Optional
import chainlit as cl
from autogen_agentchat.agents import UserProxyAgent
from autogen_core import CancellationToken

from models.code_request import CodeRequest
from models.analysis_result import AnalysisResult
from models.optimization_result import OptimizationResult
from config.settings import settings


async def user_approval_workflow(prompt: str, cancellation_token: Optional[CancellationToken] = None) -> str:
    """
    Handle user approval workflow with Chainlit action buttons.
    
    This function follows the pattern from examples/app_team_user_proxy.py
    user_action_func for approval workflows.
    
    Args:
        prompt: Prompt message to show to the user
        cancellation_token: Optional cancellation token
        
    Returns:
        User response (approve, reject, or modification request)
    """
    try:
        # Create approval action buttons
        response = await cl.AskActionMessage(
            content=f"📋 **Review Required**\n\n{prompt}",
            actions=[
                cl.Action(
                    name="approve_final", 
                    label="✅ Approve Final Code", 
                    payload={"action": "approve_final"}
                ),
                cl.Action(
                    name="approve_continue", 
                    label="👍 Approve & Continue", 
                    payload={"action": "approve_continue"}
                ),
                cl.Action(
                    name="request_changes", 
                    label="🔄 Request Changes", 
                    payload={"action": "request_changes"}
                ),
                cl.Action(
                    name="reject", 
                    label="❌ Reject", 
                    payload={"action": "reject"}
                )
            ]
        ).send()
        
        if response and response.get("payload"):
            action = response.get("payload").get("action")
            
            if action == "approve_final":
                return "APPROVE_FINAL"  # This triggers termination
            elif action == "approve_continue":
                return "APPROVE"
            elif action == "request_changes":
                # Ask for specific change requests
                change_request = await cl.AskUserMessage(
                    content="Please describe what changes you'd like to see:",
                    timeout=120
                ).send()
                
                if change_request and change_request.get("output"):
                    return f"REQUEST_CHANGES: {change_request['output']}"
                else:
                    return "REQUEST_CHANGES: Please make improvements"
            else:  # reject
                return "REJECT"
        else:
            return "User did not provide input within time limit."
            
    except TimeoutError:
        return "User did not provide input within time limit."
    except Exception as e:
        return f"Error in approval workflow: {str(e)}"


async def user_input_workflow(prompt: str, cancellation_token: Optional[CancellationToken] = None) -> str:
    """
    Handle user input workflow for text-based responses.
    
    Args:
        prompt: Prompt message to show to the user
        cancellation_token: Optional cancellation token
        
    Returns:
        User text input
    """
    try:
        response = await cl.AskUserMessage(
            content=prompt,
            timeout=120
        ).send()
        
        if response and response.get("output"):
            return response["output"]
        else:
            return "User did not provide input."
            
    except TimeoutError:
        return "User did not provide input within time limit."
    except Exception as e:
        return f"Error in input workflow: {str(e)}"


async def display_code_preview(code: str, language: str = "python") -> None:
    """
    Display code preview in Chainlit interface.
    
    Args:
        code: Code to display
        language: Programming language for syntax highlighting
    """
    try:
        await cl.Message(
            content=f"## 📝 Generated Code Preview\n\n```{language}\n{code}\n```"
        ).send()
    except Exception as e:
        await cl.Message(content=f"Error displaying code preview: {str(e)}").send()


async def display_analysis_report(analysis_data: Dict[str, Any]) -> None:
    """
    Display analysis report in Chainlit interface.
    
    Args:
        analysis_data: Analysis results to display
    """
    try:
        # Extract key information
        metrics = analysis_data.get("metrics", {})
        passed = analysis_data.get("passed", False)
        recommendations = analysis_data.get("recommendations", [])
        
        # Build report message
        status_icon = "✅" if passed else "❌"
        status_text = "PASSED" if passed else "FAILED"
        
        report_content = [
            f"## 📊 Code Quality Analysis Report",
            f"",
            f"**Status**: {status_text} {status_icon}",
            f"**Overall Score**: {metrics.get('total_score', 0):.1f}/10",
            f"",
            f"### Issues Found:",
            f"- 🔴 Syntax Errors: {metrics.get('syntax_errors', 0)}",
            f"- 🔴 Security Issues: {metrics.get('security_issues', 0)}",
            f"- 🟡 Style Violations: {metrics.get('style_violations', 0)}",
        ]
        
        if recommendations:
            report_content.append(f"")
            report_content.append(f"### 💡 Top Recommendations:")
            for i, rec in enumerate(recommendations[:3], 1):
                report_content.append(f"{i}. {rec}")
        
        await cl.Message(content="\n".join(report_content)).send()
        
    except Exception as e:
        await cl.Message(content=f"Error displaying analysis report: {str(e)}").send()


async def display_optimization_report(optimization_data: Dict[str, Any]) -> None:
    """
    Display optimization report in Chainlit interface.
    
    Args:
        optimization_data: Optimization results to display
    """
    try:
        success = optimization_data.get("success", False)
        changes_count = optimization_data.get("improvement_count", 0)
        
        status_icon = "✅" if success else "ℹ️"
        
        report_content = [
            f"## ⚡ Code Optimization Report",
            f"",
            f"**Status**: {'Optimized' if success else 'No changes needed'} {status_icon}",
            f"**Changes Applied**: {changes_count}",
        ]
        
        changes = optimization_data.get("changes_made", [])
        if changes:
            report_content.append(f"")
            report_content.append(f"### 🔧 Optimizations Applied:")
            for change in changes[:5]:
                report_content.append(f"- {change}")
        
        await cl.Message(content="\n".join(report_content)).send()
        
    except Exception as e:
        await cl.Message(content=f"Error displaying optimization report: {str(e)}").send()


async def handle_code_request_input() -> Optional[CodeRequest]:
    """
    Handle code generation request input from user.
    
    Returns:
        CodeRequest object or None if cancelled
    """
    try:
        # Ask for code description
        description_response = await cl.AskUserMessage(
            content="📝 **Describe the code you want to generate:**\n\nProvide a clear description of what you need (e.g., 'Create a Python function to calculate fibonacci numbers with error handling')",
            timeout=180
        ).send()
        
        if not description_response or not description_response.get("output"):
            return None
        
        description = description_response["output"]
        
        # Ask for programming language
        language_response = await cl.AskActionMessage(
            content="🔤 **Select the programming language:**",
            actions=[
                cl.Action(name="python", label="🐍 Python", payload={"lang": "python"}),
                cl.Action(name="javascript", label="🟨 JavaScript", payload={"lang": "javascript"}),
                cl.Action(name="typescript", label="🔷 TypeScript", payload={"lang": "typescript"}),
                cl.Action(name="java", label="☕ Java", payload={"lang": "java"}),
                cl.Action(name="go", label="🐹 Go", payload={"lang": "go"}),
            ]
        ).send()
        
        language = "python"  # Default
        if language_response and language_response.get("payload"):
            language = language_response["payload"].get("lang", "python")
        
        # Ask for additional requirements (optional)
        requirements_response = await cl.AskUserMessage(
            content="📋 **Any specific requirements?** (Optional)\n\nList any specific requirements, constraints, or preferences (e.g., 'Use recursion', 'Include error handling', 'Add comprehensive tests'). Press Enter to skip.",
            timeout=120
        ).send()
        
        requirements = []
        if requirements_response and requirements_response.get("output"):
            req_text = requirements_response["output"].strip()
            if req_text and req_text.lower() not in ["none", "no", "skip", ""]:
                # Split requirements by newlines or commas
                requirements = [req.strip() for req in req_text.replace('\n', ',').split(',') if req.strip()]
        
        # Create CodeRequest object
        code_request = CodeRequest(
            description=description,
            language=language,
            requirements=requirements,
            documentation_level="standard"
        )
        
        return code_request
        
    except TimeoutError:
        await cl.Message(content="❌ Request timed out. Please try again.").send()
        return None
    except Exception as e:
        await cl.Message(content=f"❌ Error processing request: {str(e)}").send()
        return None


def create_user_proxy_agent() -> UserProxyAgent:
    """
    Create and configure the User Proxy Agent.
    
    This function creates a UserProxyAgent following the pattern from
    examples/app_team_user_proxy.py for user interaction workflows.
    
    Returns:
        Configured UserProxyAgent for user interaction
    """
    # Create the user proxy agent with approval workflow
    agent = UserProxyAgent(
        name="user",
        input_func=user_approval_workflow,  # Use approval workflow by default
        description="User proxy agent for approval workflows and interaction"
    )
    
    return agent


def create_input_user_proxy_agent() -> UserProxyAgent:
    """
    Create a User Proxy Agent for text input workflows.
    
    Returns:
        Configured UserProxyAgent for text input
    """
    agent = UserProxyAgent(
        name="user_input",
        input_func=user_input_workflow,
        description="User proxy agent for text input workflows"
    )
    
    return agent


# Session management utilities
class SessionManager:
    """Manage user session state and history."""
    
    @staticmethod
    def get_session_data(key: str, default: Any = None) -> Any:
        """Get data from user session."""
        try:
            return cl.user_session.get(key, default)
        except:
            return default
    
    @staticmethod
    def set_session_data(key: str, value: Any) -> None:
        """Set data in user session."""
        try:
            cl.user_session.set(key, value)
        except:
            pass
    
    @staticmethod
    def get_code_history() -> list:
        """Get code generation history for the session."""
        return SessionManager.get_session_data("code_history", [])
    
    @staticmethod
    def add_to_code_history(code_data: Dict[str, Any]) -> None:
        """Add code generation result to session history."""
        history = SessionManager.get_code_history()
        history.append(code_data)
        SessionManager.set_session_data("code_history", history)
    
    @staticmethod
    def get_current_request() -> Optional[CodeRequest]:
        """Get current code request from session."""
        request_data = SessionManager.get_session_data("current_request")
        if request_data:
            try:
                return CodeRequest(**request_data)
            except:
                return None
        return None
    
    @staticmethod
    def set_current_request(request: CodeRequest) -> None:
        """Set current code request in session."""
        SessionManager.set_session_data("current_request", request.dict())


# Utility functions for user interaction
async def show_welcome_message() -> None:
    """Display welcome message to user."""
    welcome_content = """
# 🤖 欢迎使用 AutoGen 代码生成助手！

我是您的 AI 代码开发团队，由专门的智能体组成：

🧑‍💻 **代码生成器** - 根据您的需求创建高质量代码
🔍 **代码审查员** - 分析代码质量、安全性和性能  
⚡ **代码优化器** - 自动改进和重构代码

## 工作流程：
1. **描述** 您需要的代码
2. **自动生成** 代码并进行质量分析
3. **自动优化** 代码质量和性能
4. **获得** 生产就绪的优化代码

准备开始了吗？只需描述您想要构建的内容！ 🚀
"""
    
    await cl.Message(content=welcome_content).send()


async def show_help_message() -> None:
    """Display help message to user."""
    help_content = """
## 🆘 帮助 - 如何使用 AutoGen 代码生成助手

### 开始使用：
- 用自然语言描述您的代码需求
- 系统会自动检测和选择适当的编程语言
- 添加任何特定要求或约束条件

### 自动化流程：
系统将自动完成以下步骤，无需用户干预：
1. **代码生成** - 根据需求生成高质量代码
2. **质量分析** - 自动进行代码质量和安全性分析
3. **代码优化** - 自动修复问题并优化性能
4. **完成输出** - 提供最终的生产就绪代码

### 示例请求：
- "用Python写一个冒泡排序算法"
- "创建一个Flask REST API端点用于用户认证"
- "写一个JavaScript函数来验证邮箱地址"
- "实现一个Python类来处理CSV文件数据"

### 使用技巧：
- 尽量具体描述您的需求
- 提及您偏好的框架或库
- 如果重要，请包含性能或安全要求
- 可以要求添加测试或文档

需要更多帮助？随时询问！ 🤝
"""
    
    await cl.Message(content=help_content).send()