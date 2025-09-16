import sys
import logging
import asyncio
from fastapi import FastAPI
from pydantic import BaseModel
from mcp.server.fastmcp import FastMCP
from src.mcp_employee_crud.router.query_router import run_query_english
from src.mcp_employee_crud.tools.crud_tools import register_crud_tools
import uvicorn

# -----------------------
# Logging
# -----------------------
logging.basicConfig(level=logging.INFO, stream=sys.stderr)
logging.info("Starting Employee MCP + FastAPI server…")

# -----------------------
# MCP Server Setup
# -----------------------
mcp = FastMCP("employee_db_server")
register_crud_tools(mcp)

async def run_mcp():
    logging.info("Running MCP server…")
    await mcp.run_async(transport="stdio")  # async MCP server

# -----------------------
# FastAPI Setup
# -----------------------
app = FastAPI(title="Employee MCP FastAPI")

class QueryRequest(BaseModel):
    query: str

# @app.post("/query")
# async def query_db(request: QueryRequest):
#     result = run_query_english(request)
#     return {"query": request, "result": result}

@app.post("/query")
async def post_query(request: QueryRequest):
    # Wrap string in a dict so MCP can handle it
    result = await mcp.call_tool("query_database", {"user_query": request.query})
    return {"query": request.query, "result": result}


# -----------------------
# Run both MCP and FastAPI
# -----------------------
if __name__ == "__main__":
    try:
        loop = asyncio.get_event_loop()
        # Run MCP in background
        loop.create_task(run_mcp())
        # Run FastAPI server (⚠️ no reload here)
        uvicorn.run(app, host="0.0.0.0", port=8000)
    except Exception:
        import traceback
        traceback.print_exc(file=sys.stderr)
