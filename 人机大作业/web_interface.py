"""Web interface for the AI Agent demo, implemented with Gradio."""

from __future__ import annotations

import socket

import gradio as gr

from agent import AIAgent
from config import DEFAULT_API_BASE, DEFAULT_API_KEY, DEFAULT_MODEL


class WebInterface:
    """Gradio-based web UI."""

    def __init__(self) -> None:
        self.agent: AIAgent | None = None

    def initialize_agent(self, api_key: str, api_base: str, model: str) -> str:
        """Initialize the agent from the UI configuration."""
        api_key = (api_key or "").strip()
        api_base = (api_base or "").strip()
        model = (model or "").strip()

        if not api_key or api_key in {"your-api-key-here", "your-openai-api-key", "your-qwen-api-key"}:
            return "请先填写有效的 API Key。"

        if not api_base:
            return "请填写 API Base URL。"

        if not model:
            return "请填写模型名称。"

        try:
            self.agent = AIAgent(api_key=api_key, api_base=api_base, model=model)
            return "Agent 初始化成功，可以开始对话。"
        except Exception as exc:
            return f"初始化失败：{exc}"

    def chat(self, message: str, history: list[dict[str, str]] | None) -> tuple[list[dict[str, str]], str]:
        """Handle one chat turn."""
        history = history or []
        message = (message or "").strip()

        if not message:
            return history, ""

        if self.agent is None:
            history.extend(
                [
                    {"role": "user", "content": message},
                    {"role": "assistant", "content": "请先在左侧配置 API Key，并点击“初始化 Agent”。"},
                ]
            )
            return history, ""

        history.append({"role": "user", "content": message})

        try:
            response = self.agent.run(message, verbose=False)
        except Exception as exc:
            response = f"调用失败：{exc}"

        history.append({"role": "assistant", "content": response})
        return history, ""

    def clear_history(self) -> list[dict[str, str]]:
        """Clear UI and agent conversation state."""
        if self.agent:
            self.agent.messages = []
        return []

    def create_interface(self) -> gr.Blocks:
        """Create the Gradio application."""
        with gr.Blocks(title="AI Agent 演示系统") as demo:
            gr.Markdown(
                """
                # AI Agent 演示系统

                基于 ReAct (Reasoning + Acting) 模式的智能 Agent。

                功能：
                - 计算器：执行数学计算
                - 维基百科搜索：查询知识信息
                - 文件操作：读写文本文件
                - 多轮对话：支持多步骤任务
                """
            )

            with gr.Row():
                with gr.Column(scale=1):
                    gr.Markdown("### 配置")

                    api_key_input = gr.Textbox(
                        label="API Key",
                        placeholder="输入你的 API Key",
                        type="password",
                        value=DEFAULT_API_KEY,
                    )

                    api_base_input = gr.Textbox(
                        label="API Base URL",
                        value=DEFAULT_API_BASE,
                    )

                    model_input = gr.Textbox(
                        label="模型名称",
                        value=DEFAULT_MODEL,
                    )

                    init_button = gr.Button("初始化 Agent", variant="primary")
                    init_status = gr.Textbox(label="状态", interactive=False)

                    gr.Markdown(
                        """
                        ### 使用说明

                        1. 配置 API Key。
                        2. 点击“初始化 Agent”。
                        3. 在右侧输入问题。

                        ### 示例问题

                        - 计算 123 * 456
                        - 搜索爱因斯坦的信息
                        - 先查爱因斯坦的生日，然后计算他活了多少年
                        - 把 Hello World 写入 test.txt 文件
                        """
                    )

                with gr.Column(scale=2):
                    gr.Markdown("### 对话")

                    chatbot = gr.Chatbot(
                        height=500,
                        label="对话历史",
                        show_label=True,
                        placeholder="初始化 Agent 后开始提问。",
                    )

                    with gr.Row():
                        msg_input = gr.Textbox(
                            label="输入消息",
                            placeholder="输入你的问题...",
                            scale=4,
                        )
                        send_button = gr.Button("发送", variant="primary", scale=1)

                    clear_button = gr.Button("清空对话")

            init_button.click(
                fn=self.initialize_agent,
                inputs=[api_key_input, api_base_input, model_input],
                outputs=init_status,
            )

            send_button.click(
                fn=self.chat,
                inputs=[msg_input, chatbot],
                outputs=[chatbot, msg_input],
            )

            msg_input.submit(
                fn=self.chat,
                inputs=[msg_input, chatbot],
                outputs=[chatbot, msg_input],
            )

            clear_button.click(
                fn=self.clear_history,
                outputs=chatbot,
            )

        return demo


def find_available_port(start_port: int = 7860, attempts: int = 20, host: str = "127.0.0.1") -> int:
    """Return the first available localhost port starting at start_port."""
    for port in range(start_port, start_port + attempts):
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
            sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
            try:
                sock.bind((host, port))
            except OSError:
                continue
            return port

    raise OSError(f"No available port found in range {start_port}-{start_port + attempts - 1}.")


def main() -> None:
    """Start the Web UI."""
    interface = WebInterface()
    demo = interface.create_interface()
    server_host = "127.0.0.1"
    server_port = find_available_port(host=server_host)
    local_url = f"http://{server_host}:{server_port}"

    print("\n" + "=" * 60)
    print("启动 AI Agent Web 界面")
    print("=" * 60)
    print("浏览器打开显示的本地 URL 后，配置 API Key 并初始化 Agent。")
    print(f"本次使用端口：{server_port}")
    print("=" * 60 + "\n")

    print(f"Open this URL in your browser: {local_url}")

    demo.launch(
        server_name=server_host,
        server_port=server_port,
        share=False,
        show_error=True,
        theme=gr.themes.Soft(),
    )


if __name__ == "__main__":
    main()
