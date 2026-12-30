import json
import os

from dotenv import load_dotenv
from openai import AsyncOpenAI

load_dotenv()


class LLMService:

    def __init__(self, mcp_client):
        api_key = os.getenv("GROQ_API_KEY")

        if not api_key:
            raise RuntimeError(
                "GROQ_API_KEY environment variable is not set."
            )

        self.client = AsyncOpenAI(
            base_url="https://api.groq.com/openai/v1",
            api_key=api_key,
        )

        self.mcp_client = mcp_client
        self.model = "openai/gpt-oss-20b"
        self.tools = []

    async def initialize(self):
        """Discover available tools from the MCP server."""

        response = await self.mcp_client.list_tools()

        self.tools = [
            {
                "type": "function",
                "function": {
                    "name": tool.name,
                    "description": tool.description or "",
                    "parameters": tool.input_schema,
                },
            }
            for tool in response.tools
        ]

    async def _execute_tool_calls(self, message, messages):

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

                if not isinstance(arguments, dict):
                    raise ValueError("Invalid tool arguments.")

                result = await self.mcp_client.call_tool(
                    tool_call.function.name,
                    arguments,
                )

                if result.is_error:
                    tool_result = {"error": "MCP tool execution failed."}
                elif result.structured_content is not None:
                    tool_result = result.structured_content
                else:
                    tool_result = {
                        "result": [
                            block.text
                            for block in result.content
                            if hasattr(block, "text")
                        ]
                    }

            except (ValueError, TypeError, json.JSONDecodeError) as exc:
                tool_result = {"error": str(exc)}

            messages.append({
                "role": "tool",
                "tool_call_id": tool_call.id,
                "content": json.dumps(tool_result),
            })

    async def _prepare_messages(
        self,
        message: str,
        stop_after_tool_call=False,
    ):

        messages = [
            {
                "role": "system",
                "content": (
                    "You are VoxAgent, a helpful voice assistant. "
                    "Always format mathematical expressions in plain text. "
                    "Never use LaTeX or Markdown math delimiters. "
                    "Keep mathematical explanations clear and readable."
                ),
            },
            {"role": "user", "content": message},
        ]

        for _ in range(3):

            response = await self.client.chat.completions.create(
                model=self.model,
                messages=messages,
                tools=self.tools,
                tool_choice="auto",
                max_tokens=1024,
            )

            assistant_message = response.choices[0].message

            if not assistant_message.tool_calls:
                return messages, assistant_message.content or ""

            await self._execute_tool_calls(
                assistant_message,
                messages,
            )

            if stop_after_tool_call:
                return messages, ""

        raise RuntimeError("Maximum tool-call rounds exceeded.")

    async def generate_response(self, message: str) -> str:

        messages, final_response = await self._prepare_messages(message)

        if final_response:
            return final_response

        response = await self.client.chat.completions.create(
            model=self.model,
            messages=messages,
            max_tokens=1024,
        )

        return response.choices[0].message.content or ""

    async def stream_response(self, message: str):

        messages, _ = await self._prepare_messages(
            message,
            stop_after_tool_call=True,
        )

        stream = await self.client.chat.completions.create(
            model=self.model,
            messages=messages,
            max_tokens=1024,
            stream=True,
        )

        async for chunk in stream:
            content = chunk.choices[0].delta.content

            if content:
                yield content