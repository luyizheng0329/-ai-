"""Tests for the AI Agent project."""

from agent import AIAgent, Calculator, FileReadWrite, WikipediaSearch


class TestCalculator:
    """Calculator tool tests."""

    def test_basic_operations(self):
        calc = Calculator()

        assert calc.calculate("2+3") == "5"
        assert calc.calculate("10-3") == "7"
        assert calc.calculate("4*5") == "20"
        assert calc.calculate("20/4") == "5.0"

    def test_complex_expressions(self):
        calc = Calculator()

        assert calc.calculate("2+3*4") == "14"
        assert calc.calculate("(2+3)*4") == "20"
        assert calc.calculate("pow(2,10)") == "1024"

    def test_invalid_expressions(self):
        calc = Calculator()

        assert "Error" in calc.calculate("import os")
        assert "Error" in calc.calculate("2++3")


class TestWikipediaSearch:
    """Wikipedia search tool tests."""

    def test_search_success(self, monkeypatch):
        wiki = WikipediaSearch()

        class MockResponse:
            @staticmethod
            def raise_for_status():
                return None

            @staticmethod
            def json():
                return {
                    "query": {
                        "pages": {
                            "1": {
                                "extract": "Albert Einstein was a theoretical physicist."
                            }
                        }
                    }
                }

        def mock_get(*args, **kwargs):
            return MockResponse()

        monkeypatch.setattr("agent.requests.get", mock_get)

        result = wiki.search("Albert Einstein")

        assert result
        assert "Error" not in result
        assert "Einstein" in result

    def test_search_not_found(self, monkeypatch):
        wiki = WikipediaSearch()

        class MockResponse:
            @staticmethod
            def raise_for_status():
                return None

            @staticmethod
            def json():
                return {"query": {"pages": {"-1": {"missing": ""}}}}

        def mock_get(*args, **kwargs):
            return MockResponse()

        monkeypatch.setattr("agent.requests.get", mock_get)

        result = wiki.search("definitely missing page")

        assert result
        assert "Error" not in result


class TestFileReadWrite:
    """File read/write tool tests."""

    def test_write_and_read(self, tmp_path):
        file_tool = FileReadWrite()
        test_file = tmp_path / "test_temp.txt"
        test_content = "Hello, World!"

        write_result = file_tool.operate(
            action="write",
            filename=str(test_file),
            content=test_content,
        )
        assert write_result

        read_result = file_tool.operate(
            action="read",
            filename=str(test_file),
        )
        assert read_result == test_content

    def test_read_nonexistent_file(self):
        file_tool = FileReadWrite()

        result = file_tool.operate(
            action="read",
            filename="nonexistent_file_12345.txt",
        )
        assert "Error" in result

    def test_invalid_action(self):
        file_tool = FileReadWrite()

        result = file_tool.operate(
            action="invalid_action",
            filename="test_temp.txt",
        )
        assert "Error" in result


class TestAIAgent:
    """Core agent tests."""

    def test_agent_initialization(self):
        agent = AIAgent(api_key="test-key")

        assert "calculator" in agent.tools
        assert "wikipedia" in agent.tools
        assert "file_operations" in agent.tools

    def test_system_prompt_generation(self):
        agent = AIAgent(api_key="test-key")

        prompt = agent._build_system_prompt()

        assert "ReAct" in prompt
        assert "calculator" in prompt
        assert "wikipedia" in prompt
        assert "file_operations" in prompt
        assert "JSON" in prompt

    def test_json_parsing(self):
        agent = AIAgent(api_key="test-key")

        output1 = '{"thought": "test", "action": "calculator", "action_input": {"expression": "2+2"}}'
        parsed1 = agent._parse_llm_output(output1)
        assert "thought" in parsed1
        assert parsed1["action"] == "calculator"

        output2 = 'Some text before {"thought": "test", "final_answer": "42"} some text after'
        parsed2 = agent._parse_llm_output(output2)
        assert "final_answer" in parsed2
        assert parsed2["final_answer"] == "42"

        output3 = "This is not a JSON"
        parsed3 = agent._parse_llm_output(output3)
        assert "error" in parsed3

    def test_tool_execution(self):
        agent = AIAgent(api_key="test-key")

        result1 = agent._execute_action("calculator", {"expression": "2+2"})
        assert result1 == "4"

        result2 = agent._execute_action("nonexistent_tool", {})
        assert "Error" in result2

    def test_run_direct_final_answer(self, monkeypatch):
        agent = AIAgent(api_key="test-key")

        class MockResponse:
            status_code = 200
            text = "ok"

            @staticmethod
            def json():
                return {
                    "choices": [
                        {
                            "message": {
                                "content": '{"thought": "answer directly", "final_answer": "你好"}'
                            }
                        }
                    ]
                }

        def mock_post(*args, **kwargs):
            return MockResponse()

        monkeypatch.setattr("agent.requests.post", mock_post)

        assert agent.run("你好", verbose=False) == "你好"

    def test_run_tool_then_final_answer(self, monkeypatch):
        agent = AIAgent(api_key="test-key")
        responses = [
            '{"thought": "need math", "action": "calculator", "action_input": {"expression": "123*456"}}',
            '{"thought": "have result", "final_answer": "123 * 456 = 56088"}',
        ]

        class MockResponse:
            status_code = 200
            text = "ok"

            def json(self):
                return {"choices": [{"message": {"content": responses.pop(0)}}]}

        def mock_post(*args, **kwargs):
            return MockResponse()

        monkeypatch.setattr("agent.requests.post", mock_post)

        assert agent.run("计算 123 * 456", verbose=False) == "123 * 456 = 56088"

    def test_run_obvious_calculation_without_api(self, monkeypatch):
        agent = AIAgent(api_key="test-key")

        def fail_if_called(*args, **kwargs):
            raise AssertionError("LLM API should not be called for obvious arithmetic")

        monkeypatch.setattr("agent.requests.post", fail_if_called)

        assert agent.run("计算 123 * 456", verbose=False) == "123 * 456 = 56088"

    def test_run_api_connection_error(self, monkeypatch):
        agent = AIAgent(api_key="test-key")

        def mock_post(*args, **kwargs):
            raise RuntimeError("network blocked")

        monkeypatch.setattr("agent.requests.post", mock_post)

        result = agent.run("你好", verbose=False)
        assert result.startswith("API_ERROR: request failed")
        assert "network blocked" in result


    def test_run_keeps_conversation_history(self, monkeypatch):
        agent = AIAgent(api_key="test-key")
        captured_payloads = []
        responses = [
            '{"thought": "answer first", "final_answer": "first answer"}',
            '{"thought": "use history", "final_answer": "saved previous content"}',
        ]

        class MockResponse:
            status_code = 200
            text = "ok"

            def json(self):
                return {"choices": [{"message": {"content": responses.pop(0)}}]}

        def mock_post(*args, **kwargs):
            captured_payloads.append(kwargs["json"])
            return MockResponse()

        monkeypatch.setattr("agent.requests.post", mock_post)

        assert agent.run("first question", verbose=False) == "first answer"
        assert agent.run("write the above question and answer to txt", verbose=False) == "saved previous content"

        second_messages = captured_payloads[1]["messages"]
        assert {"role": "user", "content": "first question"} in second_messages
        assert {"role": "assistant", "content": "first answer"} in second_messages
        assert {"role": "user", "content": "write the above question and answer to txt"} in second_messages


class TestIntegration:
    """Integration tests."""

    def test_tool_registration(self):
        agent = AIAgent(api_key="test-key")

        def custom_tool(text: str) -> str:
            return text.upper()

        agent.register_tool(
            name="uppercase",
            description="Convert text to uppercase",
            func=custom_tool,
        )

        assert "uppercase" in agent.tools

        result = agent._execute_action("uppercase", {"text": "hello"})
        assert result == "HELLO"
