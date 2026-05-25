# AI Agent 演示系统

基于 ReAct (Reasoning + Acting) 模式的智能 AI Agent 实现

## 项目简介

本项目实现了一个功能完整的 AI Agent 系统，能够通过自然语言理解用户意图，自主选择和调用工具，完成复杂的多步骤任务。

## 核心特性

### 基础功能 ✅
- **🧮 计算器工具**: 支持基本数学运算和幂运算
- **📚 维基百科搜索**: 查询维基百科知识信息
- **📁 文件读写**: 读取和写入文本文件
- **🔄 ReAct 循环**: 实现思考-行动-观察的完整循环
- **💬 对话历史管理**: 维护多轮对话上下文

### 进阶功能 ✅
- **🌐 Web 界面**: 基于 Gradio 的友好交互界面
- **🔗 多轮对话**: 支持复杂的多步骤任务链
- **🎯 智能规划**: 自动分解复杂任务并逐步执行

## 技术架构

```
┌─────────────────────────────────────────────────┐
│                   用户界面                       │
│         (Web界面 / 命令行界面)                   │
└─────────────────┬───────────────────────────────┘
                  │
┌─────────────────▼───────────────────────────────┐
│              AI Agent 核心                       │
│  ┌──────────────────────────────────────────┐  │
│  │  Prompt 设计 (ReAct 模式)                │  │
│  │  - System Prompt                         │  │
│  │  - 工具描述                               │  │
│  │  - JSON 格式约束                          │  │
│  └──────────────────────────────────────────┘  │
│  ┌──────────────────────────────────────────┐  │
│  │  循环执行引擎                             │  │
│  │  1. 调用 LLM (思考)                       │  │
│  │  2. 解析 JSON 输出                        │  │
│  │  3. 执行工具调用                          │  │
│  │  4. 反馈结果给 LLM                        │  │
│  └──────────────────────────────────────────┘  │
│  ┌──────────────────────────────────────────┐  │
│  │  对话历史管理                             │  │
│  │  - messages 列表                          │  │
│  │  - 上下文维护                             │  │
│  └──────────────────────────────────────────┘  │
└─────────────────┬───────────────────────────────┘
                  │
┌─────────────────▼───────────────────────────────┐
│                工具层                            │
│  ┌──────────┐  ┌──────────┐  ┌──────────┐     │
│  │ 计算器   │  │ 维基百科 │  │ 文件操作 │     │
│  └──────────┘  └──────────┘  └──────────┘     │
└─────────────────────────────────────────────────┘
```

## 项目结构

```
人机大作业/
├── agent.py              # AI Agent 核心实现
├── config.py             # 配置文件
├── web_interface.py      # Web 界面 (Gradio)
├── cli.py                # 命令行界面
├── requirements.txt      # 项目依赖
├── README.md            # 项目说明
└── tests/               # 测试文件
    └── test_agent.py    # Agent 测试
```

## 安装说明

### 1. 安装依赖

```bash
pip install -r requirements.txt
```

### 2. 配置 API Key

编辑 `config.py` 文件，填入你的 API Key：

```python
# 支持多种 API
DEEPSEEK_API_KEY = "your-deepseek-api-key"  # DeepSeek (推荐)
OPENAI_API_KEY = "your-openai-api-key"      # OpenAI
QWEN_API_KEY = "your-qwen-api-key"          # 通义千问
```

## 使用方法

### 方式一：Web 界面 (推荐)

```bash
python web_interface.py
```

然后在浏览器中打开 `http://localhost:7860`

### 方式二：命令行界面

```bash
python cli.py
```

### 方式三：Python 代码调用

```python
from agent import AIAgent

# 创建 Agent
agent = AIAgent(api_key="your-api-key")

# 运行查询
result = agent.run("计算 123 * 456")
print(result)
```

## 使用示例

### 示例 1: 简单计算

**输入**: "计算 123 * 456"

**Agent 执行流程**:
1. **Thought**: 用户需要计算 123 * 456，我应该使用计算器工具
2. **Action**: calculator
3. **Action Input**: {"expression": "123*456"}
4. **Observation**: 56088
5. **Final Answer**: 123 * 456 = 56088

### 示例 2: 知识查询

**输入**: "搜索阿尔伯特·爱因斯坦的信息"

**Agent 执行流程**:
1. **Thought**: 用户想了解爱因斯坦，我应该使用维基百科搜索
2. **Action**: wikipedia
3. **Action Input**: {"query": "阿尔伯特·爱因斯坦"}
4. **Observation**: [维基百科返回的摘要信息]
5. **Final Answer**: [整理后的信息]

### 示例 3: 多步骤任务

**输入**: "先查爱因斯坦的出生日期，然后计算他活了多少年（他在1955年去世）"

**Agent 执行流程**:
1. **Thought**: 首先需要查询爱因斯坦的出生日期
2. **Action**: wikipedia
3. **Observation**: 爱因斯坦出生于1879年3月14日
4. **Thought**: 现在我知道他1879年出生，1955年去世，需要计算年数
5. **Action**: calculator
6. **Action Input**: {"expression": "1955-1879"}
7. **Observation**: 76
8. **Final Answer**: 爱因斯坦活了76年

## ReAct 模式详解

ReAct (Reasoning + Acting) 是本项目的核心设计模式：

### 工作流程

```
用户输入
   ↓
┌──────────────────────┐
│  Thought (思考)       │  ← LLM 分析当前状态，决定下一步
└──────────┬───────────┘
           ↓
┌──────────────────────┐
│  Action (行动)        │  ← 选择工具并指定参数
└──────────┬───────────┘
           ↓
┌──────────────────────┐
│  Observation (观察)   │  ← 执行工具，获取结果
└──────────┬───────────┘
           ↓
      是否完成？
       /    \
     否      是
      ↓      ↓
   重复   返回答案
```

### JSON 输出格式

Agent 使用严格的 JSON 格式与 LLM 通信：

**执行动作时**:
```json
{
    "thought": "我需要使用计算器来计算这个表达式",
    "action": "calculator",
    "action_input": {"expression": "123*456"}
}
```

**返回最终答案时**:
```json
{
    "thought": "我已经得到了所有需要的信息",
    "final_answer": "123 * 456 = 56088"
}
```

## 工具说明

### 1. 计算器 (calculator)

**功能**: 执行数学计算

**参数**:
- `expression` (str): 数学表达式

**示例**:
```json
{"expression": "2+3*4"}
{"expression": "pow(2,10)"}
```

### 2. 维基百科 (wikipedia)

**功能**: 搜索维基百科

**参数**:
- `query` (str): 搜索关键词

**示例**:
```json
{"query": "阿尔伯特·爱因斯坦"}
```

### 3. 文件操作 (file_operations)

**功能**: 读写文本文件

**参数**:
- `action` (str): "read" 或 "write"
- `filename` (str): 文件名
- `content` (str, 可选): 写入内容

**示例**:
```json
{"action": "read", "filename": "test.txt"}
{"action": "write", "filename": "test.txt", "content": "Hello World"}
```

## 技术细节

### Prompt 工程

系统提示词包含：
1. **角色定义**: 明确 Agent 的身份和能力
2. **工具描述**: 详细说明每个工具的功能和参数
3. **输出格式**: 严格的 JSON 格式约束
4. **工作流程**: ReAct 模式的执行步骤

### 错误处理

- **JSON 解析错误**: 自动反馈给 LLM 重新生成
- **工具执行错误**: 捕获异常并返回错误信息
- **最大迭代限制**: 防止无限循环（默认10次）

### 安全性

- **表达式安全**: 计算器使用受限的 eval，只允许数学运算
- **文件操作**: 仅支持文本文件读写
- **API 调用**: 支持超时设置，防止长时间阻塞

## 测试

运行测试：

```bash
pytest tests/ -v
```

## 常见问题

### Q: 如何更换 API 提供商？

A: 修改 `config.py` 中的配置：

```python
DEFAULT_API_KEY = OPENAI_API_KEY
DEFAULT_API_BASE = OPENAI_API_BASE
DEFAULT_MODEL = OPENAI_MODEL
```

### Q: 如何添加新工具？

A: 在 `agent.py` 中注册新工具：

```python
def my_tool(param1, param2):
    # 工具实现
    return result

agent.register_tool(
    name="my_tool",
    description="工具描述",
    func=my_tool
)
```

### Q: Agent 无法正确执行怎么办？

A: 检查以下几点：
1. API Key 是否正确配置
2. 网络连接是否正常
3. 查看详细日志（设置 `verbose=True`）
4. 检查 LLM 输出的 JSON 格式是否正确

## 性能优化建议

1. **使用更强大的模型**: GPT-4 > GPT-3.5 > DeepSeek
2. **调整温度参数**: 降低 temperature 可以提高输出稳定性
3. **优化 Prompt**: 提供更清晰的工具描述和示例
4. **增加工具**: 更多工具可以处理更复杂的任务

## 项目亮点

1. ✅ **完整的 ReAct 实现**: 严格遵循 Reasoning + Acting 模式
2. ✅ **模块化设计**: 工具、Agent、界面分离，易于扩展
3. ✅ **多种交互方式**: Web 界面、命令行、代码调用
4. ✅ **详细的日志**: 完整展示 Agent 的思考和执行过程
5. ✅ **错误处理**: 完善的异常捕获和错误反馈机制
6. ✅ **API 兼容性**: 支持多种 LLM API 提供商

## 学习价值

通过本项目，你将学习到：

1. **LLM 应用开发**: 如何设计 Prompt 和调用 API
2. **Agent 架构**: 理解 AI Agent 的核心工作原理
3. **ReAct 模式**: 掌握主流的 Agent 设计范式
4. **工具调用**: 如何让 LLM 与外部工具交互
5. **JSON 解析**: 结构化输出的处理方法

## 参考资料

- [ReAct 论文](https://arxiv.org/abs/2210.03629)
- [LangChain 文档](https://python.langchain.com/)
- [OpenAI Function Calling](https://platform.openai.com/docs/guides/function-calling)

## 作者

人工智能基础课程大作业 - 选题一

## 许可证

MIT License
