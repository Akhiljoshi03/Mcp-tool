"""
Auto-discovery tool registry.

Standard FastMCP examples require every tool to be manually imported and
decorated in the main server file. This registry instead scans app/tools/
for any module exposing a `register(mcp)` function, imports it, and calls
it - so adding a new tool is just "drop a file in the folder", no edits to
main.py required. This scales much better once you have 20+ tools.
"""

import importlib
import pkgutil
import logging

import app.tools as tools_package

logger = logging.getLogger("mcp_tool_server.registry")


def discover_tools(mcp) -> list[str]:
    registered = []
    for _, module_name, _ in pkgutil.iter_modules(tools_package.__path__):
        module = importlib.import_module(f"app.tools.{module_name}")
        if hasattr(module, "register"):
            tool_name = module.register(mcp)
            registered.append(tool_name)
            logger.debug("Discovered tool module: %s -> %s", module_name, tool_name)
        else:
            logger.warning("Module %s has no register(mcp) function, skipping", module_name)
    return registered
