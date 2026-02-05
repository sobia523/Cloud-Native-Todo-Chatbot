"""
MCP (Model Context Protocol) server framework for AI agent tools.
"""

import asyncio
from typing import Dict, Any, Callable, Awaitable
from pydantic import BaseModel
from mcp.server import Server
import logging

logger = logging.getLogger(__name__)

# Initialize MCP server
mcp_server = Server("todo-ai-agent-server")


class MCPCallContext(BaseModel):
    """
    Context for MCP tool calls containing user authentication info.
    """
    user_id: str
    request_metadata: Dict[str, Any] = {}


async def register_mcp_tools():
    """
    Register all MCP tools with the server.
    This function should be called during server startup.
    """
    # This will be populated with actual tool registrations
    # when the individual tools are implemented
    logger.info("MCP tools registered successfully")


def get_mcp_server():
    """
    Get the MCP server instance.

    Returns:
        Server: The MCP server instance
    """
    return mcp_server