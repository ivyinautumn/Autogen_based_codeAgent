name: "AutoGen Multi-Agent Code Generation and Quality Analysis System"
description: |

## Purpose
Build a production-ready AutoGen-based multi-agent system for intelligent code generation, quality analysis, and optimization with Chainlit web interface and streaming responses. This system demonstrates advanced multi-agent collaboration patterns for code development workflows.

## Core Principles
1. **Context is King**: Include ALL necessary documentation, examples, and caveats
2. **Validation Loops**: Provide executable tests/lints the AI can run and fix
3. **Information Dense**: Use keywords and patterns from the codebase
4. **Progressive Success**: Start simple, validate, then enhance
5. **Global rules**: Be sure to follow all rules in CLAUDE.md

---

## Goal
Create a comprehensive multi-agent system where users can request code generation through a web interface, and specialized agents collaborate to generate, analyze, and optimize code with quality assurance and user approval workflows.

## Why
- **Business value**: Automates code development workflows with built-in quality assurance
- **Integration**: Demonstrates advanced AutoGen multi-agent coordination patterns
- **Problems solved**: Reduces manual code review cycles and ensures consistent code quality
- **User impact**: Provides instant code generation with professional-grade quality analysis

## What
A web-based application where:
- Users input code requirements through Chainlit interface
- Code Generator Agent creates initial code implementations
- Code Quality Analyzer Agent performs static analysis and security checks
- Code Optimizer Agent automatically fixes detected issues
- User Proxy Agent handles approval workflows
- All agents collaborate using AutoGen's GroupChat system

### Success Criteria
- [ ] Code Generator Agent successfully creates code from natural language requirements
- [ ] Quality Analyzer Agent detects syntax, style, complexity, and security issues
- [ ] Code Optimizer Agent fixes detected problems automatically
- [ ] User Proxy Agent handles approval workflows with Chainlit UI integration
- [ ] RoundRobinGroupChat coordinates agent collaboration effectively
- [ ] Chainlit interface provides streaming responses with tool visibility
- [ ] System supports multiple programming languages and frameworks
- [ ] All tests pass and code meets quality standards

## All Needed Context

### Documentation & References
```yaml
# MUST READ - Include these in your context window
- url: https://microsoft.github.io/autogen/0.6.4/user-guide/agentchat-user-guide/index.html
  why: Core AutoGen AgentChat patterns and multi-agent system design
  
- url: https://microsoft.github.io/autogen/0.6.4/user-guide/agentchat-user-guide/tutorial/agents.html
  why: Agent creation, configuration patterns, tool registration best practices
  
- url: https://microsoft.github.io/autogen/0.6.4/user-guide/agentchat-user-guide/tutorial/teams.html
  why: Team collaboration patterns, GroupChat configurations, termination conditions
  
- url: https://microsoft.github.io/autogen/0.6.4/user-guide/agentchat-user-guide/tutorial/models.html
  why: Model configuration patterns, client setup, streaming configurations
  
- url: https://docs.chainlit.io/
  why: Web interface framework, streaming responses, user interaction patterns
  
- url: https://pylint.pycqa.org/
  why: Static code analysis integration patterns
  
- url: https://flake8.pycqa.org/
  why: Code style checking integration
  
- url: https://bandit.readthedocs.io/
  why: Security vulnerability detection patterns
  
- url: https://radon.readthedocs.io/
  why: Code complexity analysis integration
  
- url: https://docs.python.org/3/library/ast.html
  why: Python AST for code structure analysis and validation
  
- file: examples/app_agent.py
  why: Single agent pattern with tool integration and streaming
  
- file: examples/app_team.py
  why: RoundRobinGroupChat pattern with termination conditions
  
- file: examples/app_team_user_proxy.py
  why: User approval workflows and action handling patterns
  
- file: examples/model_config_template.yaml
  why: Model configuration structure for 百炼大模型 integration
  
- file: examples/README.md
  why: AutoGen integration guide and Chainlit usage patterns
```

### Current Codebase tree
```bash
.
├── examples/
│   ├── README.md                     # AutoGen + Chainlit integration guide
│   ├── app_agent.py                  # Single agent with tools pattern
│   ├── app_team.py                   # RoundRobinGroupChat pattern
│   ├── app_team_user_proxy.py        # User approval workflow pattern
│   ├── model_config.yaml             # Active model configuration
│   └── model_config_template.yaml    # Template for model setup
├── PRPs/
│   ├── EXAMPLE_multi_agent_prp.md    # Multi-agent PRP example
│   └── templates/
│       └── prp_base.md              # PRP template structure
├── INITIAL.md                        # Feature requirements specification
├── CLAUDE.md                         # Project instructions and constraints
└── README.md                         # Project overview
```

### Desired Codebase tree with files to be added
```bash
.
├── agents/
│   ├── __init__.py                   # Package initialization
│   ├── code_generator.py             # Code generation agent with prompt engineering
│   ├── code_reviewer.py              # Quality analysis agent with tool integration
│   ├── code_optimizer.py             # Code optimization and fixing agent
│   └── user_proxy.py                 # User interaction and approval agent
├── tools/
│   ├── __init__.py                   # Package initialization
│   ├── code_analysis.py              # Static analysis tools (pylint, flake8, bandit)
│   ├── complexity_analyzer.py        # Code complexity analysis (radon, AST)
│   ├── code_formatter.py             # Code formatting and style fixing
│   └── security_scanner.py           # Security vulnerability detection
├── prompts/
│   ├── __init__.py                   # Package initialization
│   ├── code_generator_prompts.py     # System messages for code generation
│   ├── code_reviewer_prompts.py      # System messages for quality analysis
│   └── code_optimizer_prompts.py     # System messages for optimization
├── models/
│   ├── __init__.py                   # Package initialization
│   ├── code_request.py               # Pydantic models for code generation requests
│   ├── analysis_result.py            # Pydantic models for analysis results
│   └── optimization_result.py        # Pydantic models for optimization results
├── config/
│   ├── __init__.py                   # Package initialization
│   └── settings.py                   # Environment and configuration management
├── tests/
│   ├── __init__.py                   # Package initialization
│   ├── test_code_generator.py        # Code generation agent tests
│   ├── test_code_reviewer.py         # Quality analyzer agent tests
│   ├── test_code_optimizer.py        # Code optimizer agent tests
│   ├── test_tools.py                 # Analysis tools tests
│   └── test_integration.py           # End-to-end system tests
├── app.py                            # Main Chainlit application entry point
├── requirements.txt                  # Updated dependencies with all tools
├── .env.example                      # Environment variables template
├── model_config.yaml                 # 百炼大模型 configuration
└── README.md                         # Comprehensive setup and usage documentation
```

### Known Gotchas & Library Quirks
```python
# CRITICAL: AutoGen requires async throughout - no sync functions in async context
# CRITICAL: Chainlit streaming requires proper ModelClientStreamingChunkEvent handling
# CRITICAL: RoundRobinGroupChat needs proper termination conditions to avoid infinite loops
# CRITICAL: Tool registration must use @agent.tool decorator pattern
# CRITICAL: User approval actions need cl.AskActionMessage for UI integration
# CRITICAL: 百炼大模型 requires specific provider configuration pattern
# CRITICAL: Static analysis tools may have different Python version requirements
# CRITICAL: Code generation prompts need careful engineering to avoid hallucination
# CRITICAL: AST parsing can fail on malformed code - need proper error handling
# CRITICAL: Security scanning tools may flag false positives - need filtering
# CRITICAL: Always use virtual environment for tool installations
# CRITICAL: Store API keys in .env, never commit them
# CRITICAL: Pydantic models need proper validation for code quality metrics
```

## Implementation Blueprint

### Data models and structure

```python
# models/code_request.py - Core data structures
from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any
from enum import Enum

class ProgrammingLanguage(str, Enum):
    PYTHON = "python"
    JAVASCRIPT = "javascript"
    TYPESCRIPT = "typescript"
    JAVA = "java"
    CSHARP = "csharp"
    GO = "go"

class CodeRequest(BaseModel):
    description: str = Field(..., description="Natural language description of required code")
    language: ProgrammingLanguage = Field(ProgrammingLanguage.PYTHON)
    framework: Optional[str] = Field(None, description="Specific framework or library requirements")
    requirements: List[str] = Field(default_factory=list, description="Specific functional requirements")
    constraints: List[str] = Field(default_factory=list, description="Technical constraints and limitations")

class QualityMetrics(BaseModel):
    complexity_score: float = Field(0.0, ge=0.0, le=10.0)
    maintainability_index: float = Field(0.0, ge=0.0, le=100.0)
    security_issues: List[str] = Field(default_factory=list)
    style_violations: List[str] = Field(default_factory=list)
    syntax_errors: List[str] = Field(default_factory=list)

class AnalysisResult(BaseModel):
    code: str = Field(..., description="Analyzed code content")
    metrics: QualityMetrics
    passed: bool = Field(False, description="Whether code passes quality checks")
    recommendations: List[str] = Field(default_factory=list)

class OptimizationResult(BaseModel):
    original_code: str
    optimized_code: str
    changes_made: List[str] = Field(default_factory=list)
    improvement_metrics: Dict[str, Any] = Field(default_factory=dict)
```

### List of tasks to be completed

```yaml
Task 1: Setup Configuration and Environment
CREATE config/settings.py:
  - PATTERN: Use pydantic-settings like examples use os.getenv
  - Load environment variables with 百炼大模型 API configuration
  - Include settings for all analysis tools
  - Validate required API keys and tool availability

CREATE .env.example:
  - Include 百炼大模型 API configuration
  - Add settings for analysis tools
  - Follow pattern from examples/model_config_template.yaml

Task 2: Implement Core Analysis Tools
CREATE tools/code_analysis.py:
  - PATTERN: Async functions like examples/app_agent.py get_weather
  - Integrate pylint, flake8, bandit for comprehensive analysis
  - Return structured analysis results
  - Handle tool execution errors gracefully

CREATE tools/complexity_analyzer.py:
  - Use radon for complexity metrics
  - Implement Python AST analysis for code structure
  - Calculate maintainability index
  - Return quantified complexity scores

CREATE tools/security_scanner.py:
  - Integrate bandit for security vulnerability detection
  - Add custom security pattern checks
  - Filter false positives appropriately
  - Return categorized security findings

Task 3: Create Specialized Agent Prompts
CREATE prompts/code_generator_prompts.py:
  - Engineer system messages for high-quality code generation
  - Include best practices and design patterns
  - Specify output format requirements
  - Add language-specific guidelines

CREATE prompts/code_reviewer_prompts.py:
  - Create system messages for thorough code analysis
  - Define quality criteria and standards
  - Specify analysis report format
  - Include improvement recommendation patterns

CREATE prompts/code_optimizer_prompts.py:
  - Design system messages for code optimization
  - Define optimization strategies and patterns
  - Specify refactoring guidelines
  - Include performance improvement focuses

Task 4: Implement Code Generator Agent
CREATE agents/code_generator.py:
  - PATTERN: Follow examples/app_agent.py AssistantAgent structure
  - Use specialized code generation prompts
  - Register code analysis tools for self-validation
  - Implement streaming response support
  - Add multi-language generation capabilities

Task 5: Implement Code Quality Analyzer Agent
CREATE agents/code_reviewer.py:
  - PATTERN: Follow examples/app_agent.py tool integration pattern
  - Register all analysis tools (static analysis, complexity, security)
  - Generate comprehensive quality reports
  - Provide specific improvement recommendations
  - Support multiple programming languages

Task 6: Implement Code Optimizer Agent
CREATE agents/code_optimizer.py:
  - PATTERN: Use agent tool registration from examples
  - Integrate code formatting and fixing tools
  - Implement automated refactoring capabilities
  - Apply optimization recommendations
  - Maintain code functionality while improving quality

Task 7: Implement User Proxy Agent
CREATE agents/user_proxy.py:
  - PATTERN: Follow examples/app_team_user_proxy.py user_action_func
  - Integrate Chainlit action buttons for approval workflow
  - Handle user feedback and modification requests
  - Implement session management for multi-turn conversations
  - Support code preview and editing capabilities

Task 8: Create Main Multi-Agent Application
CREATE app.py:
  - PATTERN: Follow examples/app_team.py RoundRobinGroupChat structure
  - Configure all four agents with proper tools and prompts
  - Implement termination conditions for workflow completion
  - Add streaming response handling with tool visibility
  - Create user session management
  - Support model configuration loading

Task 9: Add Comprehensive Testing
CREATE tests/:
  - PATTERN: Mirror examples test structure
  - Test each agent individually with mock tools
  - Test multi-agent collaboration workflows
  - Test error handling and edge cases
  - Ensure quality tool integration works correctly
  - Test with various programming languages
  - Mock external API calls appropriately

Task 10: Create Documentation and Setup
CREATE README.md:
  - PATTERN: Follow examples/README.md structure
  - Include installation and setup instructions
  - Document agent roles and capabilities
  - Provide usage examples and screenshots
  - Include configuration guide for 百炼大模型
  - Add troubleshooting section

UPDATE requirements.txt:
  - Add all analysis tools and dependencies
  - Include AutoGen and Chainlit versions
  - Add Pydantic and other necessary packages
  - Specify Python version requirements
```

### Per task pseudocode

```python
# Task 2: Code Analysis Tools
async def analyze_code_quality(code: str, language: str) -> AnalysisResult:
    """Comprehensive code quality analysis using multiple tools."""
    results = []
    
    # PATTERN: Use async tool execution like examples
    if language == "python":
        # GOTCHA: pylint requires temporary file for analysis
        with tempfile.NamedTemporaryFile(mode='w', suffix='.py', delete=False) as f:
            f.write(code)
            temp_path = f.name
        
        try:
            # Run pylint analysis
            pylint_result = await run_pylint_analysis(temp_path)
            results.append(pylint_result)
            
            # Run flake8 style check
            flake8_result = await run_flake8_analysis(temp_path)
            results.append(flake8_result)
            
            # Run bandit security scan
            bandit_result = await run_bandit_analysis(temp_path)
            results.append(bandit_result)
            
        finally:
            os.unlink(temp_path)  # CRITICAL: Clean up temp file
    
    # PATTERN: Aggregate results into structured model
    return AnalysisResult(
        code=code,
        metrics=calculate_quality_metrics(results),
        passed=all(r.score > threshold for r in results),
        recommendations=generate_recommendations(results)
    )

# Task 4: Code Generator Agent with Tools
@code_generator_agent.tool
async def validate_generated_code(
    ctx: RunContext[AgentDependencies],
    code: str,
    language: str
) -> str:
    """Validate generated code using analysis tools."""
    # CRITICAL: Self-validation pattern for quality assurance
    analysis = await analyze_code_quality(code, language)
    
    if analysis.passed:
        return f"Code validation passed. Metrics: {analysis.metrics}"
    else:
        issues = analysis.metrics.syntax_errors + analysis.metrics.style_violations
        return f"Code validation failed. Issues found: {issues[:3]}..."  # Limit for context

# Task 8: Main Application with RoundRobinGroupChat
async def create_code_development_team() -> RoundRobinGroupChat:
    """Create coordinated multi-agent team for code development."""
    # PATTERN: Follow examples/app_team.py structure
    
    # Load model configuration
    with open("model_config.yaml", "r") as f:
        model_config = yaml.safe_load(f)
    model_client = ChatCompletionClient.load_component(model_config)
    
    # Create specialized agents
    generator = CodeGeneratorAgent(
        name="code_generator",
        model_client=model_client,
        tools=[validate_generated_code],
        system_message=CODE_GENERATOR_PROMPT,
        model_client_stream=True,
        reflect_on_tool_use=True
    )
    
    reviewer = CodeReviewerAgent(
        name="code_reviewer", 
        model_client=model_client,
        tools=[analyze_code_quality, check_security, measure_complexity],
        system_message=CODE_REVIEWER_PROMPT,
        model_client_stream=True
    )
    
    optimizer = CodeOptimizerAgent(
        name="code_optimizer",
        model_client=model_client,
        tools=[fix_style_issues, optimize_performance, refactor_code],
        system_message=CODE_OPTIMIZER_PROMPT,
        model_client_stream=True
    )
    
    user_proxy = UserProxyAgent(
        name="user",
        input_func=user_approval_workflow
    )
    
    # CRITICAL: Proper termination condition to prevent infinite loops
    termination = TextMentionTermination("APPROVE_FINAL", sources=["user"])
    
    # Create coordinated team
    return RoundRobinGroupChat(
        [generator, reviewer, optimizer, user_proxy],
        termination_condition=termination
    )
```

### Integration Points
```yaml
ENVIRONMENT:
  - add to: .env
  - vars: |
      # 百炼大模型 Configuration
      BAILIAN_API_KEY=bsk-...
      BAILIAN_MODEL=qwen-max
      BAILIAN_ENDPOINT=https://dashscope.aliyuncs.com/api/v1/
      
      # Analysis Tools Configuration
      PYLINT_CONFIG_PATH=./config/pylint.rc
      FLAKE8_CONFIG_PATH=./config/setup.cfg
      BANDIT_CONFIG_PATH=./config/bandit.yaml
      
      # Application Settings
      CHAINLIT_PORT=8000
      CHAINLIT_HOST=localhost
      DEBUG_MODE=true

MODEL_CONFIG:
  - file: model_config.yaml
  - configuration: |
      provider: autogen_ext.models.openai.OpenAIChatCompletionClient
      config:
        model: qwen-max
        api_key: ${BAILIAN_API_KEY}
        base_url: ${BAILIAN_ENDPOINT}
        
DEPENDENCIES:
  - Update requirements.txt with:
    - autogen-agentchat
    - autogen-ext[openai]
    - chainlit
    - pydantic
    - pylint
    - flake8
    - bandit
    - radon
    - black
    - isort
    - python-dotenv
    - pyyaml
    - aiofiles
```

## Validation Loop

### Level 1: Syntax & Style
```bash
# Run these FIRST - fix any errors before proceeding
ruff check . --fix              # Auto-fix style issues
mypy .                          # Type checking
black .                         # Code formatting
isort .                         # Import sorting

# Expected: No errors. If errors, READ and fix.
```

### Level 2: Unit Tests
```python
# test_code_generator.py
async def test_code_generation_with_validation():
    """Test code generator creates valid code"""
    generator = create_code_generator_agent()
    result = await generator.run(
        "Create a Python function to calculate fibonacci numbers"
    )
    assert result.data
    assert "def" in result.data  # Basic function structure
    
    # Validate generated code compiles
    try:
        compile(result.data, '<string>', 'exec')
    except SyntaxError:
        pytest.fail("Generated code has syntax errors")

async def test_multi_agent_collaboration():
    """Test full workflow from generation to optimization"""
    team = await create_code_development_team()
    result = await team.run(
        task="Create a Python class for managing a simple cache with LRU eviction"
    )
    
    # Should complete workflow successfully
    assert isinstance(result, TaskResult)
    assert result.stop_reason == "Text 'APPROVE_FINAL' mentioned by agent 'user'"

# test_code_reviewer.py
async def test_quality_analysis():
    """Test code quality analyzer detects issues"""
    reviewer = create_code_reviewer_agent()
    bad_code = "def bad_func():\n  x=1+2+3+4+5\n  return x"  # Style issues
    
    result = await reviewer.run(f"Analyze this code: {bad_code}")
    assert "style" in result.data.lower()
    assert "spacing" in result.data.lower() or "format" in result.data.lower()

# test_tools.py
async def test_pylint_integration():
    """Test pylint tool integration"""
    code = "print('hello world')\n"
    result = await analyze_code_quality(code, "python")
    
    assert isinstance(result, AnalysisResult)
    assert result.code == code
    assert result.metrics.complexity_score >= 0
```

```bash
# Run tests iteratively until passing:
pytest tests/ -v --cov=agents --cov=tools --cov-report=term-missing

# If failing: Debug specific test, fix code, re-run
pytest tests/test_integration.py::test_multi_agent_collaboration -v -s
```

### Level 3: Integration Test
```bash
# Start the Chainlit application
chainlit run app.py -h

# Expected interaction in browser:
# 1. User: "Create a Python function to sort a list of dictionaries by multiple keys"
# 🤖 Code Generator: [Generates initial code]
# 🛠 Tools Used: validate_generated_code
# 
# 🤖 Code Reviewer: [Analyzes code quality]
# 🛠 Tools Used: analyze_code_quality, check_security, measure_complexity
#
# 🤖 Code Optimizer: [Optimizes code if needed]
# 🛠 Tools Used: fix_style_issues, optimize_performance
#
# 🤖 User Proxy: [Presents final code for approval]
# User: [Clicks "Approve" button]

# Verify final code is properly formatted and functional
```

## Final Validation Checklist
- [ ] All tests pass: `pytest tests/ -v`
- [ ] No linting errors: `ruff check .`
- [ ] No type errors: `mypy .`
- [ ] Code formatting consistent: `black --check .`
- [ ] 百炼大模型 API integration works
- [ ] All analysis tools (pylint, flake8, bandit, radon) functional
- [ ] Multi-agent collaboration completes successfully
- [ ] Chainlit interface provides streaming responses
- [ ] User approval workflow functions correctly
- [ ] Error cases handled gracefully
- [ ] README includes comprehensive setup instructions
- [ ] .env.example has all required variables
- [ ] Generated code passes quality checks

---

## Anti-Patterns to Avoid
- ❌ Don't hardcode API keys - use environment variables
- ❌ Don't use sync functions in async agent context
- ❌ Don't skip tool validation in code generation
- ❌ Don't ignore analysis tool failures - handle gracefully
- ❌ Don't create infinite agent loops - use proper termination
- ❌ Don't generate code without self-validation
- ❌ Don't commit .env files or API keys
- ❌ Don't skip error handling for malformed code inputs
- ❌ Don't assume all programming languages use same analysis tools
- ❌ Don't ignore security scanner false positives without filtering

## Confidence Score: 9/10

High confidence due to:
- Clear examples in the codebase showing AutoGen + Chainlit patterns
- Well-documented AutoGen API with established best practices
- Mature analysis tools with known integration patterns
- Comprehensive validation gates with multiple testing levels
- Existing model configuration templates for 百炼大模型

Minor uncertainty around:
- 百炼大模型 specific configuration nuances
- Analysis tool version compatibility across different Python versions
- Performance optimization of multi-agent workflows for large codebases

The comprehensive context provided, along with detailed implementation blueprint and validation loops, should enable successful one-pass implementation.