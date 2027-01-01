from mcp.server import MCPServer

from backend.app.tools import (
    calculate,
    get_current_time,
    get_current_weather,
)


mcp_server = MCPServer(
    "VoxAgent Tools",
    version="0.1.0",
)


@mcp_server.tool()
def calculate_expression(expression: str) -> int | float:
    """Evaluate a mathematical expression safely."""
    return calculate(expression)


@mcp_server.tool()
def get_weather(city: str) -> dict:
    """Get current weather conditions for a city."""
    return get_current_weather(city)


@mcp_server.tool()
def get_time(timezone: str) -> dict:
    """Get the current date and time in an IANA timezone, e.g. Asia/Kolkata."""
    return get_current_time(timezone)


if __name__ == "__main__":
    mcp_server.run(transport="stdio")