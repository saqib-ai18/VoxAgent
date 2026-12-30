import unittest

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
            self.assertEqual(result.structured_content["result"], 110)


if __name__ == "__main__":
    unittest.main()