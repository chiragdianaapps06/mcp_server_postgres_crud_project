from src.mcp_employee_crud.db.connection import execute_query
from src.mcp_employee_crud.utils.helper import format_rows
import psycopg2
from src.mcp_employee_crud.config import DB_CONFIG

def get_schema_description() -> str:
    """Fetch table + column info from PostgreSQL to guide LLM."""
    schema = []
    with psycopg2.connect(**DB_CONFIG) as conn:
        with conn.cursor() as cur:
            cur.execute("""
                SELECT table_name, column_name, data_type
                FROM information_schema.columns
                WHERE table_schema = 'public'
                ORDER BY table_name, ordinal_position;
            """)
            rows = cur.fetchall()
            current_table = None
            for table, column, dtype in rows:
                if table != current_table:
                    schema.append(f"\nTable: {table}")
                    current_table = table
                schema.append(f"  - {column} ({dtype})")
    return "\n".join(schema)



import google.generativeai as genai
from src.mcp_employee_crud.config import GEMINI_API_KEY

genai.configure(api_key=GEMINI_API_KEY)
import sqlparse

import re
import sqlparse

def clean_sql(sql_raw: str) -> str:
    """
    Ensure SQL has proper spaces between keywords and identifiers.
    Fix missing semicolon, remove markdown/code fences, and format.
    """
    # Remove code fences or markdown
    sql = sql_raw.replace("```sql", "").replace("```", "").strip()

    # Ensure ending semicolon
    if not sql.endswith(";"):
        sql += ";"

    # Ensure space between keywords and identifiers
    keywords = ["SELECT", "FROM", "WHERE", "LIMIT", "INSERT", "UPDATE", "DELETE", "VALUES", "SET"]
    for kw in keywords:
        # Add space before keyword if missing
        sql = re.sub(f"(?i)(?<!\\s)({kw})", r" \1", sql)
        # Add space after keyword if missing
        sql = re.sub(f"(?i)({kw})(?!\\s)", r"\1 ", sql)

    # Format nicely
    sql = sqlparse.format(sql, reindent=False, keyword_case="upper")
    return sql.strip()

def english_to_sql(query: str) -> str:
    schema = get_schema_description()
    prompt = f"""
    You are an assistant that converts English to SQL for PostgreSQL.

    Database schema:
    {schema}

    Convert this natural language query into valid SQL.
    Return ONLY valid PostgreSQL SQL.
    - Do not remove spaces between keywords and column/table names.
    - Do not include comments, markdown, or explanations.
    - Use correct capitalization and spacing.
    - Ensure the SQL is executable.

    Query: "{query}"
    """
    model = genai.GenerativeModel("gemini-1.5-flash")
    response = model.generate_content(prompt)
    sql_raw = response.text.strip()
    sql_clean = clean_sql(sql_raw)  # Use our cleaner
    return sql_clean



def run_query_english(query: str) -> str:
    """Run SQL query and format results in English."""
    sql = english_to_sql(query)
    print(sql)
    try:
        result = execute_query(sql)
        if isinstance(result, list):
            return format_rows(result) or "No rows found."
        return str(result)
    except Exception as e:
        return f"Error executing query: {e}"
