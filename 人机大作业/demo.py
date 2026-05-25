"""
Demo 演示脚本
用于录制演示视频时使用
展示 AI Agent 的核心功能
"""

from agent import AIAgent
from config import DEFAULT_API_KEY, DEFAULT_API_BASE, DEFAULT_MODEL
import time


def print_section(title: str):
    """打印章节标题"""
    print("\n" + "="*70)
    print(f"  {title}")
    print("="*70 + "\n")


def print_demo_header():
    """打印演示标题"""
    print("\n" + "#"*70)
    print("#" + " "*68 + "#")
    print("#" + " "*20 + "AI Agent 演示系统" + " "*28 + "#")
    print("#" + " "*68 + "#")
    print("#" + " "*15 + "基于 ReAct (Reasoning + Acting) 模式" + " "*15 + "#")
    print("#" + " "*68 + "#")
    print("#"*70)
    print("\n")


def demo_1_calculator(agent: AIAgent):
    """演示 1: 计算器功能"""
    print_section("演示 1: 计算器功能")

    demos = [
        ("基本运算", "计算 123 * 456"),
        ("幂运算", "2的10次方是多少？"),
        ("复杂表达式", "计算 (100 + 200) * 3 - 50")
    ]

    for name, query in demos:
        print(f"📝 {name}: {query}")
        print("-" * 70)
        result = agent.run(query, verbose=True)
        print(f"\n✅ 结果: {result}\n")
        time.sleep(1)


def demo_2_wikipedia(agent: AIAgent):
    """演示 2: 维基百科搜索"""
    print_section("演示 2: 维基百科搜索")

    demos = [
        ("搜索人物", "搜索阿尔伯特·爱因斯坦的信息"),
        ("搜索概念", "查一下图灵机是什么")
    ]

    for name, query in demos:
        print(f"📝 {name}: {query}")
        print("-" * 70)
        result = agent.run(query, verbose=True)
        print(f"\n✅ 结果: {result}\n")
        time.sleep(1)


def demo_3_file_operations(agent: AIAgent):
    """演示 3: 文件操作"""
    print_section("演示 3: 文件操作")

    # 写入文件
    print("📝 写入文件: 把 'Hello, AI Agent! 这是一个测试文件。' 写入 demo_test.txt")
    print("-" * 70)
    result1 = agent.run("把 'Hello, AI Agent! 这是一个测试文件。' 写入 demo_test.txt", verbose=True)
    print(f"\n✅ 结果: {result1}\n")
    time.sleep(1)

    # 读取文件
    print("📝 读取文件: 读取 demo_test.txt 文件的内容")
    print("-" * 70)
    result2 = agent.run("读取 demo_test.txt 文件的内容", verbose=True)
    print(f"\n✅ 结果: {result2}\n")
    time.sleep(1)


def demo_4_multi_step(agent: AIAgent):
    """演示 4: 多步骤任务（核心功能）"""
    print_section("演示 4: 多步骤任务 - AI Agent 的核心能力")

    demos = [
        (
            "任务分解与执行",
            "先查爱因斯坦的出生年份，然后计算他活了多少年（他在1955年去世）"
        ),
        (
            "信息提取与计算",
            "搜索图灵的信息，找出他的出生年份，然后计算从他出生到2024年经过了多少年"
        )
    ]

    for name, query in demos:
        print(f"📝 {name}")
        print(f"   问题: {query}")
        print("-" * 70)
        result = agent.run(query, verbose=True)
        print(f"\n✅ 最终结果: {result}\n")
        time.sleep(1)


def demo_5_complex_task(agent: AIAgent):
    """演示 5: 复杂任务链"""
    print_section("演示 5: 复杂任务链 - 展示 Agent 的规划能力")

    query = """
    请完成以下任务：
    1. 搜索阿尔伯特·爱因斯坦的信息
    2. 从信息中提取他的出生年份和去世年份
    3. 计算他活了多少年
    4. 把结果写入 einstein_summary.txt 文件
    """

    print(f"📝 复杂任务链:")
    print(query)
    print("-" * 70)
    result = agent.run(query, verbose=True)
    print(f"\n✅ 最终结果: {result}\n")


def demo_6_react_explanation(agent: AIAgent):
    """演示 6: ReAct 模式详解"""
    print_section("演示 6: ReAct 模式工作流程详解")

    print("""
    ReAct (Reasoning + Acting) 工作流程：

    ┌─────────────────────┐
    │  1. Thought (思考)   │  ← LLM 分析问题，制定策略
    └──────────┬──────────┘
               ↓
    ┌─────────────────────┐
    │  2. Action (行动)    │  ← 选择工具，构造参数
    └──────────┬──────────┘
               ↓
    ┌─────────────────────┐
    │  3. Observation      │  ← 执行工具，获取结果
    │     (观察)           │
    └──────────┬──────────┘
               ↓
          任务完成？
           /    \\
         否      是
          ↓      ↓
       重复    返回答案

    让我们通过一个实际例子来观察这个过程：
    """)

    query = "计算 pow(2, 8)，然后告诉我这个数字是多少"
    print(f"\n📝 示例问题: {query}")
    print("-" * 70)
    print("\n观察 Agent 如何一步步思考和执行：\n")

    result = agent.run(query, verbose=True)
    print(f"\n✅ 最终答案: {result}\n")


def demo_summary():
    """演示总结"""
    print_section("演示总结")

    print("""
    ✅ 已完成的功能演示：

    1. ✅ 计算器工具
       - 基本运算（加减乘除）
       - 幂运算
       - 复杂表达式

    2. ✅ 维基百科搜索
       - 人物信息查询
       - 概念知识查询

    3. ✅ 文件操作
       - 文件写入
       - 文件读取

    4. ✅ 多步骤任务
       - 任务自动分解
       - 工具链式调用
       - 上下文保持

    5. ✅ 复杂任务链
       - 多工具协同
       - 信息提取与处理
       - 结果持久化

    6. ✅ ReAct 模式
       - 思考-行动-观察循环
       - 自主规划能力
       - 错误处理与恢复

    🎯 核心特性：

    - 🧠 智能规划：自动分解复杂任务
    - 🔄 循环执行：支持多轮思考-行动
    - 💬 上下文管理：维护完整对话历史
    - 🛠️ 工具调用：灵活调用外部工具
    - 📊 详细日志：完整展示执行过程
    - ⚡ 错误处理：自动恢复和重试

    🚀 进阶功能：

    - 🌐 Web 界面（Gradio）
    - 💻 命令行界面
    - 🔌 可扩展的工具系统
    - 📝 完善的文档和测试

    📚 技术栈：

    - Python 3.x
    - LLM API (DeepSeek/OpenAI/通义千问)
    - Gradio (Web 界面)
    - Requests (HTTP 请求)

    🎓 学习价值：

    - 理解 AI Agent 的工作原理
    - 掌握 ReAct 模式的实现
    - 学习 Prompt 工程技巧
    - 了解 LLM 应用开发流程
    """)

    print("\n" + "="*70)
    print("  感谢观看！")
    print("="*70 + "\n")


def main():
    """主演示流程"""
    print_demo_header()

    # 检查 API Key
    if DEFAULT_API_KEY == "your-api-key-here" or not DEFAULT_API_KEY:
        print("⚠️  警告: 请先在 config.py 中配置有效的 API Key")
        print("   演示需要实际调用 LLM API\n")
        return

    print("🚀 正在初始化 AI Agent...")
    try:
        agent = AIAgent(
            api_key=DEFAULT_API_KEY,
            api_base=DEFAULT_API_BASE,
            model=DEFAULT_MODEL
        )
        print("✅ Agent 初始化成功！\n")
        time.sleep(1)
    except Exception as e:
        print(f"❌ 初始化失败: {e}")
        return

    # 运行演示
    try:
        # 基础功能演示
        demo_1_calculator(agent)
        demo_2_wikipedia(agent)
        demo_3_file_operations(agent)

        # 核心功能演示
        demo_4_multi_step(agent)
        demo_5_complex_task(agent)

        # ReAct 模式详解
        demo_6_react_explanation(agent)

        # 总结
        demo_summary()

    except KeyboardInterrupt:
        print("\n\n⚠️  演示被中断")
    except Exception as e:
        print(f"\n\n❌ 演示过程中出错: {e}")


if __name__ == "__main__":
    main()
