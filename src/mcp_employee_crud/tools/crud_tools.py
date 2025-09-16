from mcp.server.fastmcp import FastMCP
from src.mcp_employee_crud.router.query_router import run_query_english



def register_crud_tools(mcp: FastMCP):
    @mcp.tool()
    async def query_database(user_query: str) -> str:
        """
        Run CRUD operations in English on employee-related tables.
    
        """
        print("inside mcp toll")
        return run_query_english(user_query)


# def register_crud_tools(mcp: FastMCP):
#     @mcp.tool()
#     async def query_database(user_query: dict) -> str:
#         """
#         Run CRUD operations in English on employee-related tables.
#         user_query: {"user_query": "your English query"}
#         """
#         query_text = user_query["user_query"]
#         return run_query_english(query_text)
