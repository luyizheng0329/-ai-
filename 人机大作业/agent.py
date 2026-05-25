"""Core AI Agent implementation based on a simple ReAct loop."""

from __future__ import annotations

import ast
import json
import operator
import re
from pathlib import Path
from typing import Any, Callable

import requests


class Tool:
    """Tool wrapper used by the agent."""

    def __init__(self, name: str, description: str, func: Callable):
        self.name = name
        self.description = description
        self.func = func

    def execute(self, **kwargs) -> str:
        try:
            return str(self.func(**kwargs))
        except Exception as exc:
            return f"Error: {exc}"

    def to_dict(self) -> dict[str, str]:
        return {"name": self.name, "description": self.description}


class Calculator(Tool):
    """Calculator tool."""

    _operators = {
        ast.Add: operator.add,
        ast.Sub: operator.sub,
        ast.Mult: operator.mul,
        ast.Div: operator.truediv,
        ast.USub: operator.neg,
        ast.UAdd: operator.pos,
    }

    def __init__(self):
        super().__init__(
            name="calculator",
            description=(
                "Evaluate a simple math expression. Input schema: "
                '{"expression": "2+3*4"}. Supports +, -, *, /, parentheses, and pow(a,b).'
            ),
            func=self.calculate,
        )

    @classmethod
    def _eval_node(cls, node: ast.AST) -> int | float:
        if isinstance(node, ast.Expression):
            return cls._eval_node(node.body)

        if isinstance(node, ast.Constant) and isinstance(node.value, (int, float)):
            return node.value

        if isinstance(node, ast.BinOp) and type(node.op) in cls._operators:
            left = cls._eval_node(node.left)
            right = cls._eval_node(node.right)
            return cls._operators[type(node.op)](left, right)

        if isinstance(node, ast.UnaryOp) and type(node.op) in cls._operators:
            operand = cls._eval_node(node.operand)
            return cls._operators[type(node.op)](operand)

        if isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and node.func.id == "pow":
            if len(node.args) != 2 or node.keywords:
                raise ValueError("pow() requires exactly two positional arguments")
            return pow(cls._eval_node(node.args[0]), cls._eval_node(node.args[1]))

        raise ValueError("unsupported expression")

    @classmethod
    def calculate(cls, expression: str) -> str:
        expression = str(expression).strip()
        if not expression:
            return "Error: empty expression"

        compact_expression = expression.replace(" ", "")
        if re.search(r"(?<![*/(])\+\+|--|\*\*|//|\+-|-\+", compact_expression):
            return "Error: invalid expression"

        try:
            tree = ast.parse(expression, mode="eval")
            return str(cls._eval_node(tree))
        except Exception as exc:
            return f"Error: {exc}"


class WikipediaSearch(Tool):
    """Wikipedia search tool."""

    def __init__(self):
        super().__init__(
            name="wikipedia",
            description=(
                "Search Chinese Wikipedia and return a short summary. "
                'Input schema: {"query": "Albert Einstein"}.'
            ),
            func=self.search,
        )

    @staticmethod
    def search(query: str) -> str:
        try:
            response = requests.get(
                "https://zh.wikipedia.org/w/api.php",
                params={
                    "action": "query",
                    "format": "json",
                    "prop": "extracts",
                    "exintro": True,
                    "explaintext": True,
                    "titles": query,
                    "redirects": 1,
                },
                timeout=10,
            )
            response.raise_for_status()
            data = response.json()

            pages = data.get("query", {}).get("pages", {})
            if not pages:
                return "No related Wikipedia page found."

            page = next(iter(pages.values()))
            if "missing" in page:
                return f"No Wikipedia page found for '{query}'."

            extract = page.get("extract", "").strip()
            if not extract:
                return "No summary found."

            return extract[:500] + ("..." if len(extract) > 500 else "")
        except Exception as exc:
            return f"Error: Wikipedia search failed - {exc}"


class FileReadWrite(Tool):
    """Text file read/write tool."""

    def __init__(self):
        super().__init__(
            name="file_operations",
            description=(
                "Read or write text files. Input schema for read: "
                '{"action": "read", "filename": "test.txt"}. '
                "Input schema for write: "
                '{"action": "write", "filename": "test.txt", "content": "Hello"}.'
            ),
            func=self.operate,
        )

    @staticmethod
    def operate(action: str, filename: str, content: str | None = None) -> str:
        path = Path(filename)

        try:
            if action == "read":
                return path.read_text(encoding="utf-8")

            if action == "write":
                if content is None:
                    return "Error: write action requires content"
                path.write_text(content, encoding="utf-8")
                return f"Successfully wrote file {filename}"

            return f"Error: unsupported action '{action}'"
        except Exception as exc:
            return f"Error: {exc}"


class AIAgent:
    """Simple ReAct-style AI Agent."""

    def __init__(self, api_key: str, api_base: str = "https://api.deepseek.com", model: str = "deepseek-chat"):
        self.api_key = api_key
        self.api_base = api_base.rstrip("/")
        self.model = model
        self.tools: dict[str, Tool] = {}
        self.messages: list[dict[str, str]] = []
        self.max_iterations = 6
        self._register_default_tools()

    def _register_default_tools(self) -> None:
        calc = Calculator()
        self.register_tool(calc.name, calc.description, calc.calculate)

        wiki = WikipediaSearch()
        self.register_tool(wiki.name, wiki.description, wiki.search)

        file_tool = FileReadWrite()
        self.register_tool(file_tool.name, file_tool.description, file_tool.operate)

    def register_tool(self, name: str, description: str, func: Callable) -> None:
        self.tools[name] = Tool(name, description, func)

    def _build_system_prompt(self) -> str:
        tools_desc = "\n".join(f"- {tool.name}: {tool.description}" for tool in self.tools.values())

        return f"""You are an AI Agent that can answer directly or use tools with the ReAct pattern.

Available tools:
{tools_desc}

You must reply with exactly one valid JSON object and no Markdown.

If you need a tool, use this format:
{{
  "thought": "short reason",
  "action": "tool_name",
  "action_input": {{"param": "value"}}
}}

If you can answer now, use this format:
{{
  "thought": "short reason",
  "final_answer": "answer to the user"
}}

Rules:
- Output only JSON.
- Use final_answer for normal questions that do not require tools.
- Use calculator for math.
- Use wikipedia only when external factual lookup is needed.
- Use the conversation history to resolve references such as "above", "previous", "it", or "the first two questions".
- After an Observation, decide whether another tool is needed or return final_answer.
"""

    def _ensure_system_message(self) -> None:
        """Initialize the conversation with one current system prompt."""
        system_prompt = self._build_system_prompt()

        if not self.messages:
            self.messages.append({"role": "system", "content": system_prompt})
            return

        if self.messages[0].get("role") == "system":
            self.messages[0]["content"] = system_prompt
            return

        self.messages.insert(0, {"role": "system", "content": system_prompt})

    def _call_llm(self, messages: list[dict[str, str]]) -> str:
        headers = {
            "Content-Type": "application/json",
            "Authorization": f"Bearer {self.api_key}",
        }
        payload = {
            "model": self.model,
            "messages": [
                {"role": str(msg["role"]), "content": str(msg["content"])}
                for msg in messages
                if "role" in msg and "content" in msg
            ],
            "temperature": 0.2,
            "max_tokens": 2000,
        }

        try:
            response = requests.post(
                f"{self.api_base}/chat/completions",
                headers=headers,
                json=payload,
                timeout=30,
            )
        except Exception as exc:
            return f"API_ERROR: request failed - {exc}"

        if response.status_code != 200:
            error_detail = response.text
            try:
                error_json = response.json()
                error_detail = error_json.get("error", {}).get("message", response.text)
            except Exception:
                pass
            return f"API_ERROR: {response.status_code} - {error_detail}"

        try:
            result = response.json()
            return result["choices"][0]["message"]["content"]
        except Exception as exc:
            return f"API_ERROR: invalid response - {exc}; raw={response.text[:500]}"

    def _parse_llm_output(self, output: str) -> dict[str, Any]:
        cleaned = output.strip()

        if cleaned.startswith("```"):
            cleaned = re.sub(r"^```(?:json)?\s*", "", cleaned)
            cleaned = re.sub(r"\s*```$", "", cleaned)

        try:
            return json.loads(cleaned)
        except json.JSONDecodeError:
            json_match = re.search(r"\{.*\}", cleaned, re.DOTALL)
            if json_match:
                try:
                    return json.loads(json_match.group())
                except json.JSONDecodeError as exc:
                    return {"error": f"JSON parse error: {exc}", "raw_output": output}

        return {"error": "Could not parse JSON", "raw_output": output}

    def _execute_action(self, action: str, action_input: dict[str, Any]) -> str:
        if action not in self.tools:
            return f"Error: tool '{action}' does not exist"

        if not isinstance(action_input, dict):
            return "Error: action_input must be an object"

        return self.tools[action].execute(**action_input)

    def _try_local_calculation(self, user_input: str) -> str | None:
        """Handle obvious arithmetic locally so demos do not depend on the LLM."""
        text = str(user_input).strip()
        if not text:
            return None

        expression_match = re.search(
            r"(?:计算|算一下|calculate)?\s*"
            r"(pow\s*\(\s*[-+]?\d+(?:\.\d+)?\s*,\s*[-+]?\d+(?:\.\d+)?\s*\)"
            r"|[-+]?\d+(?:\.\d+)?(?:\s*[+\-*/]\s*[-+]?\d+(?:\.\d+)?)+)",
            text,
            re.IGNORECASE,
        )
        if not expression_match:
            return None

        expression = expression_match.group(1)
        result = Calculator.calculate(expression)
        if result.startswith("Error:"):
            return None

        return f"{expression} = {result}"

    def run(self, user_input: str, verbose: bool = True) -> str:
        self._ensure_system_message()

        local_result = self._try_local_calculation(user_input)
        if local_result is not None:
            self.messages.append({"role": "user", "content": user_input})
            self.messages.append({"role": "assistant", "content": local_result})
            return local_result

        self.messages.append({"role": "user", "content": user_input})

        if verbose:
            print(f"\nUser: {user_input}\n")

        last_error = ""
        for iteration in range(self.max_iterations):
            if verbose:
                print(f"--- iteration {iteration + 1} ---")

            llm_output = self._call_llm(self.messages)
            if llm_output.startswith("API_ERROR:"):
                return llm_output

            if verbose:
                print(f"LLM output: {llm_output}\n")

            parsed = self._parse_llm_output(llm_output)
            if "error" in parsed:
                last_error = parsed["error"]
                self.messages.append({"role": "assistant", "content": llm_output})
                self.messages.append(
                    {
                        "role": "user",
                        "content": (
                            "Your previous response was not valid JSON. "
                            'Return exactly one JSON object with either "final_answer" '
                            'or both "action" and "action_input".'
                        ),
                    }
                )
                continue

            if "final_answer" in parsed:
                final_answer = str(parsed["final_answer"])
                self.messages.append({"role": "assistant", "content": final_answer})
                return final_answer

            action = parsed.get("action")
            action_input = parsed.get("action_input", {})

            if not action:
                return f"Error: model response did not include action or final_answer. Raw response: {llm_output}"

            observation = self._execute_action(str(action), action_input)
            if verbose:
                print(f"Action: {action}")
                print(f"Input: {action_input}")
                print(f"Observation: {observation}\n")

            self.messages.append({"role": "assistant", "content": llm_output})
            self.messages.append({"role": "user", "content": f"Observation: {observation}"})

        detail = f" Last parse error: {last_error}" if last_error else ""
        return f"Reached the maximum number of iterations without a final answer.{detail}"

    def chat(self, user_input: str, verbose: bool = True) -> str:
        return self.run(user_input, verbose)


def main() -> None:
    agent = AIAgent(api_key="your-api-key-here")
    result = agent.run("Calculate 123 * 456", verbose=True)
    print(result)


if __name__ == "__main__":
    main()
