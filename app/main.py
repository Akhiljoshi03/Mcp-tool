"""
MCP Tool Server
----------------
Exposes a set of tools to AI agents over the Model Context Protocol (MCP),
with an additional FastAPI layer for health checks, metrics, and API-key
protected direct HTTP access to the same tools.

Original additions on top of the standard FastMCP boilerplate:
  * Auto-discovery tool registry (drop a file in app/tools/, it's registered)
  * Per-API-key rate limiting (token bucket, in-memory)
  * Structured JSON logging with request IDs
  * /health and /metrics endpoints
  * Simple API key auth for the HTTP surface
"""

import logging
import time
import uuid
from contextlib import asynccontextmanager

from fastapi import FastAPI, Header, HTTPException, Request
from fastapi.responses import JSONResponse
from fastmcp import FastMCP

from app.config import settings
from app.rate_limiter import RateLimiter
from app.tool_registry import discover_tools
from app.logging_config import configure_logging

configure_logging()
logger = logging.getLogger("mcp_tool_server")

mcp = FastMCP("agentic-tool-server")
rate_limiter = RateLimiter(capacity=settings.rate_limit_capacity, refill_per_sec=settings.rate_limit_refill)

# Auto-discover and register every tool module in app/tools/
TOOLS = discover_tools(mcp)
logger.info("Registered %d tools: %s", len(TOOLS), ", ".join(TOOLS))

REQUEST_COUNT = {"total": 0, "by_tool": {}}


@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("MCP Tool Server starting up with tools: %s", TOOLS)
    yield
    logger.info("MCP Tool Server shutting down")


api = FastAPI(title="MCP Tool Server", version="1.0.0", lifespan=lifespan)


def check_api_key(x_api_key: str | None):
    if settings.api_keys and x_api_key not in settings.api_keys:
        raise HTTPException(status_code=401, detail="Invalid or missing API key")


@api.middleware("http")
async def add_request_id(request: Request, call_next):
    request_id = str(uuid.uuid4())
    start = time.time()
    response = await call_next(request)
    duration_ms = round((time.time() - start) * 1000, 2)
    response.headers["X-Request-ID"] = request_id
    logger.info(
        "request_id=%s method=%s path=%s status=%s duration_ms=%s",
        request_id, request.method, request.url.path, response.status_code, duration_ms,
    )
    return response


@api.get("/health")
async def health():
    return {"status": "ok", "tools_registered": len(TOOLS)}


@api.get("/metrics")
async def metrics():
    return REQUEST_COUNT


@api.get("/tools")
async def list_tools(x_api_key: str | None = Header(default=None)):
    check_api_key(x_api_key)
    return {"tools": TOOLS}


@api.post("/tools/{tool_name}/invoke")
async def invoke_tool(tool_name: str, payload: dict, x_api_key: str | None = Header(default=None)):
    """Direct HTTP invocation of a registered MCP tool, with rate limiting."""
    check_api_key(x_api_key)

    if tool_name not in TOOLS:
        raise HTTPException(status_code=404, detail=f"Tool '{tool_name}' not found")

    if not rate_limiter.allow(x_api_key or "anonymous"):
        raise HTTPException(status_code=429, detail="Rate limit exceeded, slow down")

    REQUEST_COUNT["total"] += 1
    REQUEST_COUNT["by_tool"][tool_name] = REQUEST_COUNT["by_tool"].get(tool_name, 0) + 1

    try:
        result = await mcp.call_tool(tool_name, payload)
        serialized = result.model_dump() if hasattr(result, "model_dump") else str(result)
        return JSONResponse(content={"tool": tool_name, "result": serialized})
    except Exception as exc:
        logger.exception("Tool invocation failed: %s", tool_name)
        raise HTTPException(status_code=500, detail=str(exc))


# Mount the MCP protocol server (for real agent clients speaking MCP directly)
mcp_app = mcp.http_app(path="/mcp")
api.mount("/", mcp_app)


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(api, host="0.0.0.0", port=settings.port)
