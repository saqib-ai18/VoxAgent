import json
import unittest
from types import SimpleNamespace
from unittest.mock import Mock

from backend.app.llm import LLMService


class LLMToolCallingTests(unittest.TestCase):

    def setUp(self):
        self.service = LLMService.__new__(LLMService)
        self.service.model = "openai/gpt-oss-20b"
        self.service.client = Mock()

    def test_normal_response_without_tool_call(self):
        message = SimpleNamespace(
            content="Hello!",
            tool_calls=None,
        )

        self.service.client.chat.completions.create.return_value = (
            SimpleNamespace(
                choices=[SimpleNamespace(message=message)]
            )
        )

        result = self.service.generate_response("Say hello")

        self.assertEqual(result, "Hello!")
        self.service.client.chat.completions.create.assert_called_once()

    def test_calculator_tool_call(self):
        tool_call = SimpleNamespace(
            id="call_123",
            function=SimpleNamespace(
                name="calculate",
                arguments=json.dumps({"expression": "10 + 5"}),
            ),
        )

        first_response = SimpleNamespace(
            content=None,
            tool_calls=[tool_call],
        )

        final_response = SimpleNamespace(
            content="The answer is 15.",
            tool_calls=None,
        )

        self.service.client.chat.completions.create.side_effect = [
            SimpleNamespace(
                choices=[SimpleNamespace(message=first_response)]
            ),
            SimpleNamespace(
                choices=[SimpleNamespace(message=final_response)]
            ),
        ]

        result = self.service.generate_response("What is 10 + 5?")

        self.assertEqual(result, "The answer is 15.")
        self.assertEqual(
            self.service.client.chat.completions.create.call_count,
            2,
        )

    def test_calculator_tool_call_streaming(self):
        tool_call = SimpleNamespace(
            id="call_456",
            function=SimpleNamespace(
                name="calculate",
                arguments=json.dumps({"expression": "20 * 5"}),
            ),
        )

        first_response = SimpleNamespace(
            content=None,
            tool_calls=[tool_call],
        )

        chunks = [
            SimpleNamespace(
                choices=[
                    SimpleNamespace(
                        delta=SimpleNamespace(content="The answer ")
                    )
                ]
            ),
            SimpleNamespace(
                choices=[
                    SimpleNamespace(
                        delta=SimpleNamespace(content="is 100.")
                    )
                ]
            ),
        ]

        self.service.client.chat.completions.create.side_effect = [
            SimpleNamespace(
                choices=[SimpleNamespace(message=first_response)]
            ),
            iter(chunks),
        ]

        result = "".join(
            self.service.stream_response(
                "Calculate 20 multiplied by 5"
            )
        )

        self.assertEqual(result, "The answer is 100.")

        self.assertEqual(
            self.service.client.chat.completions.create.call_count,
            2,
        )

        streaming_call = (
            self.service.client.chat.completions.create.call_args_list[1]
        )

        self.assertTrue(streaming_call.kwargs["stream"])

        messages = streaming_call.kwargs["messages"]

        self.assertTrue(
            any(message["role"] == "tool" for message in messages)
        )


if __name__ == "__main__":
    unittest.main()