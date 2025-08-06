## FEATURE:

基于AutoGen框架的智能代码生成和质量检查多智能体系统，包含以下核心功能：

### 主要功能模块：
1. **代码生成智能体 (Code Generator Agent)**
   - 根据用户需求生成初始代码
   - 支持多种编程语言和框架
   - 基于最佳实践和设计模式生成代码

2. **代码质量检查智能体 (Code Quality Analyzer Agent)**
   - 静态代码分析（语法检查、风格检查）
   - 代码复杂度分析
   - 安全漏洞检测
   - 性能问题识别
   - 代码可维护性评估

3. **代码优化智能体 (Code Optimizer Agent)**
   - 自动修复发现的问题
   - 代码重构和优化
   - 性能改进建议
   - 代码风格统一

4. **用户代理智能体 (User Proxy Agent)**
   - 与用户交互
   - 需求确认和澄清
   - 结果展示和反馈收集

5. **Chainlit Web界面**
   提供流式响应的现代化Web聊天界面

6. **模型配置**
   默认使用阿里旗下的百炼大模型平台在线api调用方式来使用LLM模型

### 技术特性：
- 基于AutoGen的GroupChat实现多智能体协作
- 使用Chainlit提供友好的Web界面
- 支持流式响应和实时反馈
- 集成多种代码分析工具
- 可配置的模型后端支持

## EXAMPLES:

在 `examples/` 文件夹中，您可以参考以下示例来理解如何构建多智能体应用：

- `examples/app_agent.py` - 单智能体示例，展示基本的AutoGen智能体配置
- `examples/app_team.py` - 多智能体团队示例，展示RoundRobinGroupChat的使用
- `examples/app_team_user_proxy.py` - 包含用户代理的团队示例，展示用户交互模式
- `examples/model_config_template.yaml` - 模型配置文件模板
- `examples/README.md` - 详细的Autogen集成指南和Chainlit使用指南

这些示例展示了：
- 如何配置AutoGen智能体
- 如何实现流式响应
- 如何集成工具函数
- 如何构建多智能体协作系统
- 如何处理用户交互和审批流程

## DOCUMENTATION:

### AutoGen官方文档：
- [AutoGen AgentChat用户指南](https://microsoft.github.io/autogen/0.6.4/user-guide/agentchat-user-guide/index.html)
- [智能体教程](https://microsoft.github.io/autogen/0.6.4/user-guide/agentchat-user-guide/tutorial/agents.html)
- [团队协作教程](https://microsoft.github.io/autogen/0.6.4/user-guide/agentchat-user-guide/tutorial/teams.html)
- [模型配置](https://microsoft.github.io/autogen/0.6.4/user-guide/agentchat-user-guide/tutorial/models.html)

### 代码质量分析工具：
- [pylint](https://pylint.pycqa.org/) - Python代码静态分析
- [flake8](https://flake8.pycqa.org/) - 代码风格检查
- [bandit](https://bandit.readthedocs.io/) - 安全漏洞检测
- [radon](https://radon.readthedocs.io/) - 代码复杂度分析

### Chainlit文档：
- [Chainlit官方文档](https://docs.chainlit.io/) - Web界面框架

### Python AST模板文档:
- [Python AST官方文档](https://docs.python.org/3/library/ast.html)

## OTHER CONSIDERATIONS:

### 项目结构要求：
- 使用模块化设计，将不同功能分离到独立文件中
- 实现适当的错误处理和日志记录
- 提供完整的测试覆盖
- 包含详细的文档和示例

### 环境配置：
- 需要配置模型API密钥（OpenAI、Claude等）
- 使用python_dotenv管理环境变量
- 提供.env.example模板文件
- 虚拟环境已设置，包含必要的依赖

### 代码质量标准：
- 遵循PEP8代码风格
- 使用类型提示
- 编写完整的文档字符串
- 实现适当的异常处理
- 确保代码的可测试性

### 用户体验考虑：
- 提供清晰的用户界面
- 实现实时进度反馈
- 支持代码预览和编辑
- 提供详细的分析报告
- 支持多种编程语言

### 扩展性设计：
- 支持插件式工具集成
- 可配置的代码质量标准
- 支持自定义代码生成模板
- 可扩展的智能体角色定义
