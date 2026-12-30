from mcp.server import MCPServer

from backend.app.tools import calculate


mcp_server = MCPServer(
    "VoxAgent Tools",
    version="0.1.0",
)


@mcp_server.tool()
def calculate_expression(expression: str) -> int | float:
    """Evaluate a mathematical expression safely."""
    return calculate(expression)


if __name__ == "__main__":
    mcp_server.run(transport="stdio")