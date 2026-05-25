"""调试测试 - 打印详细的 API 请求信息"""
from agent import AIAgent
from config import DEFAULT_API_KEY, DEFAULT_API_BASE, DEFAULT_MODEL
import json

# 创建 Agent
agent = AIAgent(
    api_key=DEFAULT_API_KEY,
    api_base=DEFAULT_API_BASE,
    model=DEFAULT_MODEL
)

# 构建消息
messages = [
    {"role": "system", "content": agent._build_system_prompt()},
    {"role": "user", "content": "计算 123 * 456"}
]

print("=" * 70)
print("API 配置:")
print(f"  API Base: {agent.api_base}")
print(f"  Model: {agent.model}")
print(f"  API Key: {agent.api_key[:10]}...{agent.api_key[-5:]}")
print()

print("=" * 70)
print("发送的消息格式:")
print(json.dumps(messages, ensure_ascii=False, indent=2))
print()

print("=" * 70)
print("开始测试...")
print()

result = agent.run("计算 123 * 456", verbose=True)
print(f"\n最终结果: {result}")
