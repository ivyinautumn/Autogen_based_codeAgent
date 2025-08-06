"""
Configuration settings for AutoGen multi-agent code system.

This module handles environment variables and tool configurations
following the pattern from examples/model_config_template.yaml.
"""

import os
from typing import Optional, List
from pydantic import BaseModel, Field
from pydantic_settings import BaseSettings


class BailianConfig(BaseModel):
    """百炼大模型 (Bailian) API configuration."""
    
    api_key: str = Field(..., description="百炼大模型 API key")
    model: str = Field("qwen-max", description="Model name to use")
    endpoint: str = Field(
        "https://dashscope.aliyuncs.com/api/v1/",
        description="API endpoint URL"
    )


class AnalysisToolsConfig(BaseModel):
    """Configuration for code analysis tools."""
    
    pylint_config_path: Optional[str] = Field(
        None, description="Path to pylint configuration file"
    )
    flake8_config_path: Optional[str] = Field(
        None, description="Path to flake8 configuration file"
    )
    bandit_config_path: Optional[str] = Field(
        None, description="Path to bandit configuration file"
    )
    max_complexity: int = Field(10, description="Maximum cyclomatic complexity")
    security_confidence_level: str = Field(
        "medium", description="Bandit confidence level (low/medium/high)"
    )


class ChainlitConfig(BaseModel):
    """Chainlit web interface configuration."""
    
    port: int = Field(8000, description="Chainlit server port")
    host: str = Field("localhost", description="Chainlit server host")
    debug_mode: bool = Field(False, description="Enable debug mode")


class QualityThresholds(BaseModel):
    """Quality thresholds for code analysis."""
    
    min_maintainability_index: float = Field(
        70.0, ge=0.0, le=100.0, description="Minimum maintainability index"
    )
    max_complexity_score: float = Field(
        5.0, ge=0.0, le=10.0, description="Maximum complexity score"
    )
    max_security_issues: int = Field(
        0, ge=0, description="Maximum allowed security issues"
    )
    max_style_violations: int = Field(
        5, ge=0, description="Maximum allowed style violations"
    )


class Settings(BaseSettings):
    """Main application settings."""
    
    # 百炼大模型 Configuration
    bailian_api_key: str = Field(..., description="百炼大模型 API key")
    bailian_model: str = Field("qwen-max", description="百炼大模型 model name")
    bailian_endpoint: str = Field(
        "https://dashscope.aliyuncs.com/api/v1/",
        description="百炼大模型 API endpoint"
    )
    
    # Analysis Tools Configuration
    pylint_config_path: Optional[str] = Field(
        None, description="Path to pylint configuration file"
    )
    flake8_config_path: Optional[str] = Field(
        None, description="Path to flake8 configuration file" 
    )
    bandit_config_path: Optional[str] = Field(
        None, description="Path to bandit configuration file"
    )
    
    # Application Settings
    chainlit_port: int = Field(8000, description="Chainlit server port")
    chainlit_host: str = Field("localhost", description="Chainlit server host")
    debug_mode: bool = Field(False, description="Enable debug mode")
    
    # Quality Thresholds
    min_maintainability_index: float = Field(70.0, ge=0.0, le=100.0)
    max_complexity_score: float = Field(5.0, ge=0.0, le=10.0)
    max_security_issues: int = Field(0, ge=0)
    max_style_violations: int = Field(5, ge=0)
    
    # Tool Availability Checks
    supported_languages: str = Field(
        default="python,javascript,typescript,java,go",
        description="Comma-separated list of supported programming languages"
    )
    
    # Temp Directory for Analysis
    temp_analysis_dir: str = Field(
        "/tmp/autogen_analysis", description="Temporary directory for code analysis"
    )
    
    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
        case_sensitive = False
    
    def get_bailian_config(self) -> BailianConfig:
        """Get 百炼大模型 configuration."""
        return BailianConfig(
            api_key=self.bailian_api_key,
            model=self.bailian_model,
            endpoint=self.bailian_endpoint
        )
    
    def get_analysis_tools_config(self) -> AnalysisToolsConfig:
        """Get analysis tools configuration."""
        return AnalysisToolsConfig(
            pylint_config_path=self.pylint_config_path,
            flake8_config_path=self.flake8_config_path,
            bandit_config_path=self.bandit_config_path
        )
    
    def get_chainlit_config(self) -> ChainlitConfig:
        """Get Chainlit configuration."""
        return ChainlitConfig(
            port=self.chainlit_port,
            host=self.chainlit_host,
            debug_mode=self.debug_mode
        )
    
    def get_quality_thresholds(self) -> QualityThresholds:
        """Get quality thresholds configuration."""
        return QualityThresholds(
            min_maintainability_index=self.min_maintainability_index,
            max_complexity_score=self.max_complexity_score,
            max_security_issues=self.max_security_issues,
            max_style_violations=self.max_style_violations
        )
    
    def get_supported_languages(self) -> List[str]:
        """Get list of supported programming languages."""
        return [lang.strip() for lang in self.supported_languages.split(",")]
    
    def validate_tool_availability(self) -> bool:
        """Validate that required analysis tools are available."""
        required_tools = ["pylint", "flake8", "bandit", "radon"]
        for tool in required_tools:
            # Windows compatible command check
            try:
                import subprocess
                result = subprocess.run(
                    ["python", "-m", tool, "--help"], 
                    capture_output=True, 
                    timeout=5
                )
                if result.returncode != 0:
                    print(f"Warning: {tool} is not available")
            except (subprocess.TimeoutExpired, FileNotFoundError):
                print(f"Warning: {tool} is not available")
                return False
        return True


# Global settings instance
settings = Settings()