import json
import os

from dotenv import load_dotenv
from openai import OpenAI

from backend.app.tools import calculate

load_dotenv()


CALCULATOR_TOOL = {
    "type": "function",
    "function": {
        "name": "calculate",
        "description": (
            "Evaluate a mathematical expression. "
            "Use this tool when the user asks for calculations."
        ),
        "parameters": {
            "type": "object",
            "properties": {
                "expression": {
                    "type": "string",
                    "description": "The mathematical expression to calculate.",
                }
            },
            "required": ["expression"],
            "additionalProperties": False,
        },
    },
}


class LLMService:

    def __init__(self):
        api_key = os.getenv("GROQ_API_KEY")

        if not api_key:
            raise RuntimeError(
                "GROQ_API_KEY environment variable is not set."
            )

        self.client = OpenAI(
            base_url="https://api.groq.com/openai/v1",
            api_key=api_key,
        )

        self.model = "openai/gpt-oss-20b"

    def _execute_tool_calls(self, message, messages):

        messages.append({
            "role": "assistant",
            "content": message.content,
            "tool_calls": [
                {
                    "id": tool_call.id,
                    "type": "function",
                    "function": {
                        "name": tool_call.function.name,
                        "arguments": tool_call.function.arguments,
                    },
                }
                for tool_call in message.tool_calls
            ],
        })

        for tool_call in message.tool_calls:
            try:
                arguments = json.loads(
                    tool_call.function.arguments
                )

                if tool_call.function.name != "calculate":
                    raise ValueError("Unknown tool.")

                if not isinstance(arguments, dict):
                    raise ValueError("Invalid calculator arguments.")

                if set(arguments) != {"expression"}:
                    raise ValueError("Invalid calculator arguments.")

                result = calculate(arguments["expression"])
                print(f"[Tool] Calculator executed: {arguments['expression']} = {result}")

                tool_result = {"result": result}

            except (
                ValueError,
                KeyError,
                TypeError,
                json.JSONDecodeError,
            ) as exc:

                tool_result = {"error": str(exc)}

            messages.append({
                "role": "tool",
                "tool_call_id": tool_call.id,
                "content": json.dumps(tool_result),
            })

    def _prepare_messages(self, message: str,stop_after_tool_call=False):

        messages = [
            {
                "role": "system",
                "content": (
                    "You are VoxAgent, a helpful voice assistant. "
                    "Always format mathematical expressions in plain text. "
                    "Never use LaTeX, Markdown math delimiters, or LaTeX commands. "
                    "Use symbols such as +, -, *, /, and = where appropriate. "
                    "Keep mathematical explanations clear and readable."
                ),
         },
        {"role": "user", "content": message},
    ]

        for _ in range(3):

            response = self.client.chat.completions.create(
                model=self.model,
                messages=messages,
                tools=[CALCULATOR_TOOL],
                tool_choice="auto",
                max_tokens=1024,
            )

            assistant_message = response.choices[0].message

            if not assistant_message.tool_calls:
                return messages, assistant_message.content or ""

            self._execute_tool_calls(
                assistant_message,
                messages,
            )
            if stop_after_tool_call:
                return messages, ""

        raise RuntimeError("Maximum tool-call rounds exceeded.")

    def generate_response(self, message: str) -> str:

        messages, final_response = self._prepare_messages(message)

        if final_response:
            return final_response

        response = self.client.chat.completions.create(
            model=self.model,
            messages=messages,
            max_tokens=1024,
        )

        return response.choices[0].message.content or ""

    def stream_response(self, message: str):

        messages, final_response = self._prepare_messages(
            message,
            stop_after_tool_call=True,
        )

        stream = self.client.chat.completions.create(
            model=self.model,
            messages=messages,
            max_tokens=1024,
            stream=True,
        )

        for chunk in stream:

            content = chunk.choices[0].delta.content

            if content:
                yield content
