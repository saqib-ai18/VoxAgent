import json
import unittest
from types import SimpleNamespace
from unittest.mock import AsyncMock, Mock

from backend.app.llm import LLMService


class LLMToolCallingTests(unittest.IsolatedAsyncioTestCase):

    async def asyncSetUp(self):
        self.mcp_client = Mock()

        self.mcp_client.call_tool = AsyncMock(
            return_value=SimpleNamespace(
                is_error=False,
                structured_content={"result": 15},
                content=[],
            )
        )

        self.service = LLMService.__new__(LLMService)
        self.service.mcp_client = self.mcp_client
        self.service.model = "openai/gpt-oss-20b"

        self.service.tools = [
            {
                "type": "function",
                "function": {
                    "name": "calculate_expression",
                    "description": "Evaluate a mathematical expression safely.",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "expression": {"type": "string"}
                        },
                        "required": ["expression"],
                    },
                },
            }
        ]

        self.service.client = Mock()
        self.service.client.chat.completions.create = AsyncMock()

    async def test_normal_response_without_tool_call(self):

        message = SimpleNamespace(
            content="Hello!",
            tool_calls=None,
        )

        self.service.client.chat.completions.create.return_value = (
            SimpleNamespace(
                choices=[
                    SimpleNamespace(message=message)
                ]
            )
        )

        result = await self.service.generate_response("Say hello")

        self.assertEqual(result, "Hello!")

        self.service.client.chat.completions.create.assert_awaited_once()

    async def test_calculator_tool_call(self):

        tool_call = SimpleNamespace(
            id="call_123",
            function=SimpleNamespace(
                name="calculate_expression",
                arguments=json.dumps({"expression": "10 + 5"}),
            ),
        )

        responses = [
            SimpleNamespace(
                choices=[
                    SimpleNamespace(
                        message=SimpleNamespace(
                            content=None,
                            tool_calls=[tool_call],
                        )
                    )
                ]
            ),
            SimpleNamespace(
                choices=[
                    SimpleNamespace(
                        message=SimpleNamespace(
                            content="The answer is 15.",
                            tool_calls=None,
                        )
                    )
                ]
            ),
        ]

        self.service.client.chat.completions.create.side_effect = responses

        result = await self.service.generate_response(
            "What is 10 + 5?"
        )

        self.assertEqual(result, "The answer is 15.")

        self.mcp_client.call_tool.assert_awaited_once_with(
            "calculate_expression",
            {"expression": "10 + 5"},
        )

    async def test_calculator_tool_call_streaming(self):

        tool_call = SimpleNamespace(
            id="call_456",
            function=SimpleNamespace(
                name="calculate_expression",
                arguments=json.dumps({"expression": "20 * 5"}),
            ),
        )

        first_response = SimpleNamespace(
            choices=[
                SimpleNamespace(
                    message=SimpleNamespace(
                        content=None,
                        tool_calls=[tool_call],
                    )
                )
            ]
        )

        async def mock_stream():
            for content in ("The answer ", "is 100."):
                yield SimpleNamespace(
                    choices=[
                        SimpleNamespace(
                            delta=SimpleNamespace(content=content)
                        )
                    ]
                )

        self.service.client.chat.completions.create.side_effect = [
            first_response,
            mock_stream(),
        ]

        result = "".join(
            [
                chunk
                async for chunk in self.service.stream_response(
                    "Calculate 20 multiplied by 5"
                )
            ]
        )

        self.assertEqual(result, "The answer is 100.")

        self.mcp_client.call_tool.assert_awaited_once_with(
            "calculate_expression",
            {"expression": "20 * 5"},
        )

    async def test_mcp_tool_discovery(self):

        input_schema = {
            "type": "object",
            "properties": {
                "expression": {"type": "string"}
            },
            "required": ["expression"],
        }

        self.mcp_client.list_tools = AsyncMock(
            return_value=SimpleNamespace(
                tools=[
                    SimpleNamespace(
                        name="calculate_expression",
                        description="Evaluate a mathematical expression safely.",
                        input_schema=input_schema,
                    )
                ]
            )
        )

        await self.service.initialize()

        self.assertEqual(len(self.service.tools), 1)

        discovered_tool = self.service.tools[0]["function"]

        self.assertEqual(
            discovered_tool["name"],
            "calculate_expression",
        )

        self.assertEqual(
            discovered_tool["parameters"],
            input_schema,
        )

        self.mcp_client.list_tools.assert_awaited_once()


if __name__ == "__main__":
    unittest.main()