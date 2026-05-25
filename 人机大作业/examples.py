"""
示例脚本 - 演示 AI Agent 的各种使用场景
"""

from agent import AIAgent
from config import DEFAULT_API_KEY, DEFAULT_API_BASE, DEFAULT_MODEL


def example_1_simple_calculation():
    """示例 1: 简单计算"""
    print("\n" + "="*60)
    print("示例 1: 简单计算")
    print("="*60)

    agent = AIAgent(api_key=DEFAULT_API_KEY, api_base=DEFAULT_API_BASE, model=DEFAULT_MODEL)

    queries = [
        "计算 123 * 456",
        "2的10次方是多少？",
        "计算 (100 + 200) * 3"
    ]

    for query in queries:
        print(f"\n查询: {query}")
        result = agent.run(query, verbose=False)
        print(f"结果: {result}")


def example_2_wikipedia_search():
    """示例 2: 维基百科搜索"""
    print("\n" + "="*60)
    print("示例 2: 维基百科搜索")
    print("="*60)

    agent = AIAgent(api_key=DEFAULT_API_KEY, api_base=DEFAULT_API_BASE, model=DEFAULT_MODEL)

    queries = [
        "搜索阿尔伯特·爱因斯坦的信息",
        "查一下图灵机是什么",
        "告诉我关于人工智能的信息"
    ]

    for query in queries:
        print(f"\n查询: {query}")
        result = agent.run(query, verbose=False)
        print(f"结果: {result}")


def example_3_file_operations():
    """示例 3: 文件操作"""
    print("\n" + "="*60)
    print("示例 3: 文件操作")
    print("="*60)

    agent = AIAgent(api_key=DEFAULT_API_KEY, api_base=DEFAULT_API_BASE, model=DEFAULT_MODEL)

    # 写入文件
    print("\n查询: 把 'Hello, AI Agent!' 写入 demo.txt 文件")
    result1 = agent.run("把 'Hello, AI Agent!' 写入 demo.txt 文件", verbose=False)
    print(f"结果: {result1}")

    # 读取文件
    print("\n查询: 读取 demo.txt 文件的内容")
    result2 = agent.run("读取 demo.txt 文件的内容", verbose=False)
    print(f"结果: {result2}")


def example_4_multi_step_task():
    """示例 4: 多步骤任务"""
    print("\n" + "="*60)
    print("示例 4: 多步骤任务")
    print("="*60)

    agent = AIAgent(api_key=DEFAULT_API_KEY, api_base=DEFAULT_API_BASE, model=DEFAULT_MODEL)

    queries = [
        "先查爱因斯坦的出生年份，然后计算他活了多少年（他在1955年去世）",
        "搜索图灵的信息，然后把摘要写入 turing.txt 文件",
        "计算 100 的平方，然后告诉我这个数字是多少"
    ]

    for query in queries:
        print(f"\n查询: {query}")
        result = agent.run(query, verbose=True)
        print(f"\n最终结果: {result}")


def example_5_complex_reasoning():
    """示例 5: 复杂推理任务"""
    print("\n" + "="*60)
    print("示例 5: 复杂推理任务")
    print("="*60)

    agent = AIAgent(api_key=DEFAULT_API_KEY, api_base=DEFAULT_API_BASE, model=DEFAULT_MODEL)

    query = """
    请帮我完成以下任务：
    1. 搜索阿尔伯特·爱因斯坦的信息
    2. 从信息中提取他的出生年份
    3. 计算从他出生到2024年经过了多少年
    4. 把结果写入 einstein_age.txt 文件
    """

    print(f"\n查询: {query}")
    result = agent.run(query, verbose=True)
    print(f"\n最终结果: {result}")


def main():
    """主函数"""
    print("\n" + "#"*60)
    print("# AI Agent 示例演示")
    print("#"*60)

    # 检查 API Key
    if DEFAULT_API_KEY == "your-api-key-here" or not DEFAULT_API_KEY:
        print("\n⚠️  警告: 请先在 config.py 中配置有效的 API Key")
        print("   这些示例需要实际调用 LLM API 才能运行\n")
        return

    try:
        # 运行示例
        example_1_simple_calculation()
        example_2_wikipedia_search()
        example_3_file_operations()
        example_4_multi_step_task()
        example_5_complex_reasoning()

        print("\n" + "#"*60)
        print("# 所有示例运行完成！")
        print("#"*60 + "\n")

    except Exception as e:
        print(f"\n❌ 错误: {e}")


if __name__ == "__main__":
    main()
