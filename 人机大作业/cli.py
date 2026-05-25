"""
命令行界面 - 简单的交互式命令行
"""

from agent import AIAgent
from config import DEFAULT_API_KEY, DEFAULT_API_BASE, DEFAULT_MODEL
import sys


def print_banner():
    """打印欢迎横幅"""
    banner = """
    ╔══════════════════════════════════════════════════════════╗
    ║                                                          ║
    ║              🤖 AI Agent 演示系统                        ║
    ║                                                          ║
    ║          基于 ReAct (Reasoning + Acting) 模式            ║
    ║                                                          ║
    ╚══════════════════════════════════════════════════════════╝

    可用工具:
      🧮 计算器 - 执行数学计算
      📚 维基百科 - 搜索知识信息
      📁 文件操作 - 读写文本文件

    命令:
      /help  - 显示帮助
      /clear - 清空对话历史
      /exit  - 退出程序

    ══════════════════════════════════════════════════════════
    """
    print(banner)


def print_help():
    """打印帮助信息"""
    help_text = """
    ═══════════════════════════════════════════════════════════
    📖 帮助信息

    示例问题:
      • "计算 123 * 456"
      • "2的10次方是多少？"
      • "搜索阿尔伯特·爱因斯坦"
      • "先查爱因斯坦的生日，然后计算他活了多少年"
      • "把 'Hello World' 写入 test.txt 文件"
      • "读取 test.txt 文件的内容"

    命令:
      /help  - 显示此帮助信息
      /clear - 清空对话历史
      /exit  - 退出程序

    ═══════════════════════════════════════════════════════════
    """
    print(help_text)


def main():
    """主函数"""
    print_banner()

    # 检查 API Key
    if DEFAULT_API_KEY == "your-api-key-here" or not DEFAULT_API_KEY:
        print("⚠️  警告: 请先在 config.py 中配置有效的 API Key")
        print("   支持的 API: DeepSeek, OpenAI, 通义千问等\n")

        api_key = input("请输入 API Key (或按 Enter 使用默认配置): ").strip()
        if api_key:
            api_key_to_use = api_key
        else:
            api_key_to_use = DEFAULT_API_KEY
    else:
        api_key_to_use = DEFAULT_API_KEY

    # 初始化 Agent
    print("🚀 正在初始化 Agent...")
    try:
        agent = AIAgent(
            api_key=api_key_to_use,
            api_base=DEFAULT_API_BASE,
            model=DEFAULT_MODEL
        )
        print("✅ Agent 初始化成功！\n")
    except Exception as e:
        print(f"❌ 初始化失败: {e}")
        sys.exit(1)

    # 主循环
    print("💬 开始对话 (输入 /help 查看帮助, /exit 退出)\n")

    while True:
        try:
            # 获取用户输入
            user_input = input("\n👤 你: ").strip()

            if not user_input:
                continue

            # 处理命令
            if user_input == "/exit":
                print("\n👋 再见！")
                break

            elif user_input == "/help":
                print_help()
                continue

            elif user_input == "/clear":
                agent.messages = []
                print("✅ 对话历史已清空")
                continue

            # 处理正常输入
            print("\n🤖 Agent:")
            print("─" * 60)

            result = agent.run(user_input, verbose=True)

            print("─" * 60)

        except KeyboardInterrupt:
            print("\n\n👋 再见！")
            break

        except Exception as e:
            print(f"\n❌ 错误: {e}")


if __name__ == "__main__":
    main()
