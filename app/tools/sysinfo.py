"""Tool: server_info - lets an agent introspect what server it is talking to."""

import platform
import time

START_TIME = time.time()


def register(mcp) -> str:

    @mcp.tool()
    def server_info() -> dict:
        """Return basic info about this MCP server instance (uptime, platform)."""
        return {
            "platform": platform.system(),
            "python_version": platform.python_version(),
            "uptime_seconds": round(time.time() - START_TIME, 1),
        }

    return "server_info"

