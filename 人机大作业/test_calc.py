"""测试计算器功能"""
from agent import AIAgent
from config import DEFAULT_API_KEY, DEFAULT_API_BASE, DEFAULT_MODEL

# 创建 Agent
agent = AIAgent(
    api_key=DEFAULT_API_KEY,
    api_base=DEFAULT_API_BASE,
    model=DEFAULT_MODEL
)

# 测试计算
print("测试: 计算 123 * 456")
result = agent.run("计算 123 * 456", verbose=True)
print(f"\n最终结果: {result}")
