import json
import unittest
from unittest.mock import patch

from mcp import Client

from backend.app.mcp_server import mcp_server


class TestMCPServer(unittest.IsolatedAsyncioTestCase):

    async def test_calculator_tool(self):

        async with Client(mcp_server, raise_exceptions=True) as client:

            tools = await client.list_tools()
            tool_names = [tool.name for tool in tools.tools]

            self.assertIn("calculate_expression", tool_names)

            result = await client.call_tool(
                "calculate_expression",
                {"expression": "25 * 4 + 10"},
            )

            self.assertFalse(result.is_error)

            response_data = json.loads(result.content[0].text)

            self.assertEqual(response_data, 110)

    async def test_weather_tool(self):

        async with Client(mcp_server, raise_exceptions=True) as client:

            tools = await client.list_tools()
            tool_names = [tool.name for tool in tools.tools]

            self.assertIn("get_weather", tool_names)

            expected_weather = {
                "city": "Bengaluru",
                "temperature_c": 25.5,
                "conditions": "Clear sky",
            }

            with patch(
                "backend.app.mcp_server.get_current_weather",
                return_value=expected_weather,
            ):
                result = await client.call_tool(
                    "get_weather",
                    {"city": "Bengaluru"},
                )

            self.assertFalse(result.is_error)

            response_data = json.loads(result.content[0].text)

            self.assertEqual(response_data, expected_weather)

    async def test_time_tool(self):

        async with Client(mcp_server, raise_exceptions=True) as client:

            tools = await client.list_tools()
            tool_names = [tool.name for tool in tools.tools]

            self.assertIn("get_time", tool_names)

            result = await client.call_tool(
                "get_time",
                {"timezone": "Asia/Kolkata"},
            )

            self.assertFalse(result.is_error)

            response_data = json.loads(result.content[0].text)

            self.assertEqual(
                response_data["timezone"],
                "Asia/Kolkata",
            )

            self.assertIn("date", response_data)
            self.assertIn("time", response_data)


if __name__ == "__main__":
    unittest.main()