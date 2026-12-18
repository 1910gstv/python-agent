from strands.tools.mcp import MCPClient
from mcp.client.streamable_http import streamablehttp_client

stripe_mcp = MCPClient(
        lambda: streamablehttp_client(
            url="",
            headers={}
    )
)