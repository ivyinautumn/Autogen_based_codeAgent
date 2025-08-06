"""
AutoGen Multi-Agent Code Generation and Quality Analysis System

This is the main Chainlit application that coordinates multiple specialized agents
for intelligent code generation, quality analysis, and optimization workflows.

Based on AutoGen 0.6.4 patterns and Chainlit integration.
"""

import os
import yaml
from typing import List, cast, Optional
import asyncio

import chainlit as cl
from autogen_agentchat.base import TaskResult
from autogen_agentchat.conditions import TextMentionTermination
from autogen_agentchat.messages import ModelClientStreamingChunkEvent, TextMessage
from autogen_agentchat.teams import RoundRobinGroupChat
from autogen_core import CancellationToken
from autogen_core.models import ChatCompletionClient
from dotenv import load_dotenv

# Import our specialized agents
from agents.code_generator import create_code_generator_agent
from agents.code_reviewer import create_code_reviewer_agent
from agents.code_optimizer import create_code_optimizer_agent
from agents.user_proxy import (
    create_user_proxy_agent, 
    show_welcome_message, 
    show_help_message,
    handle_code_request_input,
    SessionManager,
    display_code_preview,
    display_analysis_report,
    display_optimization_report
)
from models.code_request import CodeRequest
from config.settings import settings

# Load environment variables
load_dotenv()


@cl.set_starters  # type: ignore
async def set_starters() -> List[cl.Starter]:
    """Set up starter prompts for the Chainlit interface."""
    return [
        cl.Starter(
            label="🐍 Python 函数",
            message="用Python写一个计算阶乘的函数，包含错误处理和输入验证",
        ),
        cl.Starter(
            label="🌐 REST API",
            message="用Python Flask创建一个用户认证的REST API端点，使用JWT令牌",
        ),
        cl.Starter(
            label="📊 数据处理",
            message="写一个Python脚本来处理CSV文件并生成统计报告",
        ),
        cl.Starter(
            label="🔍 算法实现",
            message="用Python实现二分查找算法，包含完整的测试",
        ),
        cl.Starter(
            label="💾 数据库操作",
            message="创建一个Python类来使用SQLAlchemy进行数据库操作，包含适当的错误处理",
        ),
        cl.Starter(
            label="❓ 自定义需求",
            message="我有一个特定的代码需求...",
        ),
    ]


@cl.on_chat_start  # type: ignore
async def start_chat() -> None:
    """
    Initialize the chat session and create the multi-agent team.
    
    This function follows the pattern from examples/app_team_user_proxy.py
    for setting up the RoundRobinGroupChat with specialized agents.
    """
    try:
        # Show welcome message
        await show_welcome_message()
        
        # Load model configuration
        model_config_path = "model_config.yaml"
        if not os.path.exists(model_config_path):
            # Check examples directory
            model_config_path = "examples/model_config.yaml"
            if not os.path.exists(model_config_path):
                await cl.Message(
                    content="❌ **Configuration Error**\n\nModel configuration file not found. Please ensure `model_config.yaml` exists."
                ).send()
                return
        
        with open(model_config_path, "r", encoding="utf-8") as f:
            model_config = yaml.safe_load(f)
        
        model_client = ChatCompletionClient.load_component(model_config)
        
        # Create specialized agents
        code_generator = create_code_generator_agent(model_client)
        code_reviewer = create_code_reviewer_agent(model_client) 
        code_optimizer = create_code_optimizer_agent(model_client)
        user_proxy = create_user_proxy_agent()
        
        # Set up termination condition with multiple safeguards
        termination = TextMentionTermination("WORKFLOW_COMPLETE", sources=["code_optimizer"])
        
        # Create RoundRobinGroupChat team with explicit turn limits
        # Order: Generator -> Reviewer -> Optimizer (one cycle only)
        team = RoundRobinGroupChat(
            [code_generator, code_reviewer, code_optimizer],
            termination_condition=termination,
            max_turns=3  # Limit to exactly one cycle: Gen->Review->Optimize
        )
        
        # Store team and components in user session
        cl.user_session.set("team", team)  # type: ignore
        cl.user_session.set("model_client", model_client)  # type: ignore
        cl.user_session.set("agents", {  # type: ignore
            "generator": code_generator,
            "reviewer": code_reviewer,
            "optimizer": code_optimizer
        })
        
        # Initialize session data
        SessionManager.set_session_data("conversation_count", 0)
        SessionManager.set_session_data("code_history", [])
        
        await cl.Message(
            content="🚀 **系统已就绪！**\n\n您的AI开发团队已准备好。选择一个快速开始选项或描述您想要构建的内容！"
        ).send()
        
    except Exception as e:
        await cl.Message(
            content=f"❌ **Initialization Error**\n\nFailed to initialize the system: {str(e)}\n\nPlease check your configuration and try again."
        ).send()


@cl.on_message  # type: ignore
async def handle_message(message: cl.Message) -> None:
    """
    Handle incoming messages and coordinate the multi-agent workflow.
    
    This function follows the pattern from examples/app_team_user_proxy.py
    for handling messages with RoundRobinGroupChat and streaming responses.
    """
    try:
        # Get the team from user session
        team = cast(RoundRobinGroupChat, cl.user_session.get("team"))  # type: ignore
        
        if not team:
            await cl.Message(content="❌ System not initialized. Please refresh the page.").send()
            return
        
        # Handle special commands
        user_message = message.content.strip().lower()
        
        if user_message in ["help", "/help", "?", "/?"]:
            await show_help_message()
            return
        
        if user_message in ["reset", "/reset", "restart", "/restart"]:
            await handle_reset()
            return
        
        if user_message in ["history", "/history"]:
            await show_code_history()
            return
        
        # Handle custom request dialog
        if "custom request" in user_message or "specific code requirement" in user_message:
            code_request = await handle_code_request_input()
            if not code_request:
                return
            
            # Store the request
            SessionManager.set_current_request(code_request)
            
            # Create detailed message for agents
            agent_message = f"""
**Code Generation Request:**

**Description:** {code_request.description}
**Language:** {code_request.language.value}
**Requirements:** {', '.join(code_request.requirements) if code_request.requirements else 'None specified'}
**Documentation Level:** {code_request.documentation_level}

Please generate high-quality, production-ready code that meets these requirements.
"""
            message_content = agent_message
        else:
            message_content = message.content
        
        # Show processing message
        processing_msg = await cl.Message(content="🤖 **正在处理您的请求...**\n\n您的AI开发团队正在工作中！").send()
        
        # Stream the messages from the team
        streaming_response: Optional[cl.Message] = None
        current_agent = ""
        
        async for msg in team.run_stream(
            task=[TextMessage(content=message_content, source="user")],
            cancellation_token=CancellationToken(),
        ):
            if isinstance(msg, ModelClientStreamingChunkEvent):
                # Handle streaming response from agents
                if streaming_response is None or current_agent != msg.source:
                    # Start a new streaming response or switch agents
                    if streaming_response is not None:
                        await streaming_response.send()
                    
                    current_agent = msg.source
                    agent_emoji = get_agent_emoji(msg.source)
                    streaming_response = cl.Message(
                        content=f"## {agent_emoji} {msg.source.replace('_', ' ').title()}\n\n",
                        author=msg.source
                    )
                
                # Stream the content
                await streaming_response.stream_token(msg.content)
                
            elif streaming_response is not None:
                # Finish current streaming response
                await streaming_response.send()
                streaming_response = None
                
                # Add some spacing between agents
                await cl.Message(content="---").send()
                
            elif isinstance(msg, TaskResult):
                # Handle task completion
                await processing_msg.remove()
                
                final_message_parts = ["## 🎉 **代码生成完成！**", ""]
                
                if msg.stop_reason:
                    if "WORKFLOW_COMPLETE" in msg.stop_reason:
                        final_message_parts.append("✅ **代码生成、分析和优化流程已完成**")
                        
                        # Update session statistics
                        count = SessionManager.get_session_data("conversation_count", 0)
                        SessionManager.set_session_data("conversation_count", count + 1)
                        
                    else:
                        final_message_parts.append(f"**终止原因:** {msg.stop_reason}")
                else:
                    final_message_parts.append("**工作流程已终止**")
                
                final_message_parts.extend([
                    "",
                    "🔄 **准备接受您的下一个请求！**",
                    "",
                    "💡 **提示:** 输入 'help' 获取帮助，或输入 'history' 查看历史代码生成记录。"
                ])
                
                await cl.Message(content="\n".join(final_message_parts)).send()
                
                break
    
    except Exception as e:
        await cl.Message(
            content=f"❌ **Error Processing Request**\n\n{str(e)}\n\nPlease try again or contact support if the issue persists."
        ).send()


def get_agent_emoji(agent_name: str) -> str:
    """Get emoji representation for agent."""
    emoji_map = {
        "code_generator": "🧑‍💻",
        "code_reviewer": "🔍", 
        "code_optimizer": "⚡",
        "user": "👤"
    }
    return emoji_map.get(agent_name, "🤖")


async def handle_reset() -> None:
    """Handle system reset request."""
    try:
        # Clear session data
        SessionManager.set_session_data("code_history", [])
        SessionManager.set_session_data("conversation_count", 0)
        SessionManager.set_session_data("current_request", None)
        
        await cl.Message(
            content="🔄 **System Reset Complete**\n\nSession data cleared. Ready for new requests!"
        ).send()
        
    except Exception as e:
        await cl.Message(content=f"❌ Reset failed: {str(e)}").send()


async def show_code_history() -> None:
    """Show code generation history for the session."""
    try:
        history = SessionManager.get_code_history()
        
        if not history:
            await cl.Message(
                content="📋 **Code History**\n\nNo code has been generated in this session yet."
            ).send()
            return
        
        history_content = ["## 📋 **Code Generation History**", ""]
        
        for i, entry in enumerate(history, 1):
            language = entry.get("language", "unknown")
            description = entry.get("description", "No description")
            timestamp = entry.get("timestamp", "Unknown time")
            
            history_content.append(f"### {i}. {language.title()} Code")
            history_content.append(f"**Description:** {description}")
            history_content.append(f"**Generated:** {timestamp}")
            history_content.append("")
        
        conversation_count = SessionManager.get_session_data("conversation_count", 0)
        history_content.append(f"**Total Conversations:** {conversation_count}")
        
        await cl.Message(content="\n".join(history_content)).send()
        
    except Exception as e:
        await cl.Message(content=f"❌ Error retrieving history: {str(e)}").send()


# Error handling
@cl.on_stop  # type: ignore
async def on_stop():
    """Handle session stop."""
    print("Session stopped")


# Health check function
async def health_check() -> bool:
    """Check if the system is healthy."""
    try:
        # Check if model config exists
        if not os.path.exists("model_config.yaml") and not os.path.exists("examples/model_config.yaml"):
            return False
        
        # Check if required environment variables are set
        required_env_vars = ["BAILIAN_API_KEY"]
        for var in required_env_vars:
            if not os.getenv(var):
                return False
        
        return True
        
    except Exception:
        return False


if __name__ == "__main__":
    # This allows running the app directly for development
    print("🚀 Starting AutoGen Multi-Agent Code System...")
    print("📁 Working directory:", os.getcwd())
    print("🔧 Loading configuration...")
    
    # Check system health
    if not asyncio.run(health_check()):
        print("❌ System health check failed!")
        print("Please ensure:")
        print("  - model_config.yaml exists")
        print("  - Environment variables are set (check .env.example)")
        exit(1)
    
    print("✅ System ready!")
    print("🌐 Run with: chainlit run app.py -h")
    print("📚 Visit: http://localhost:8000")