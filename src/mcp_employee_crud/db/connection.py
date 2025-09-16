import psycopg2
from psycopg2.extras import RealDictCursor
from src.mcp_employee_crud.config import DB_CONFIG

def get_connection():
    return psycopg2.connect(**DB_CONFIG, cursor_factory=RealDictCursor)

def execute_query(sql: str, params: tuple = None):
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(sql, params)
            if cur.description:  # SELECT query
                return cur.fetchall()
            conn.commit()
            return {"status": "success", "rows_affected": cur.rowcount}
