import psycopg2
import sqlglot
from sqlglot import exp

from .dbconnection import db_connect

# Node types that must not appear anywhere in the parsed query, including
# nested inside a CTE (e.g. `WITH x AS (DELETE FROM t RETURNING *) SELECT * FROM x`).
_FORBIDDEN_NODE_TYPES = (
    exp.Insert,
    exp.Update,
    exp.Delete,
    exp.Drop,
    exp.Alter,
    exp.Create,
    exp.TruncateTable,
    exp.Command,  # catch-all sqlglot uses for statements it can't otherwise classify
)


def is_safe_query(sql_text: str) -> bool:
    """Allow only read-only SELECT statement.

    A plain "does it start with a dangerous keyword" check is trivially
    bypassed by statement stacking (`SELECT 1; DROP TABLE t;`), a leading
    comment, or DML tucked inside a CTE. Parse the SQL into an AST instead
    and reject anything that isn't exactly one SELECT with no forbidden
    node anywhere in its tree. This is a defense-in-depth layer, not a
    substitute for running queries under a least-privilege, read-only DB role.
    """
    try:
        statements = [s for s in sqlglot.parse(sql_text, read="postgres") if s is not None]
    except sqlglot.errors.ParseError:
        return False

    if len(statements) != 1:
        return False 

    stmt = statements[0]
    if not isinstance(stmt, exp.Select):
        return False

    if any(stmt.find(node_type) is not None for node_type in _FORBIDDEN_NODE_TYPES):
        return False

    return True


def execute_query(session_id: str, sql: str) -> dict:
    print(f"[sql] execute_query called for session_id={session_id}")
    print(f"[sql] SQL to execute: {sql}")
    if not is_safe_query(sql):
        print("[sql] Query rejected by safety check")
        return {
            "success": False,
            "error": "Query rejected — only SELECT queries are allowed"
        }

    try:
        conn, cursor = db_connect(session_id)
        print("[sql] Database connection established")
        cursor.execute(sql)
        rows = cursor.fetchall()
        columns = [desc[0] for desc in cursor.description]
        conn.close()
        print(
            f"[sql] Query succeeded with column_count={len(columns)} row_count={len(rows)}"
        )

        return {
            "success": True,
            "columns": columns,
            "rows": [list(row) for row in rows],
            "row_count": len(rows)
        }

    except psycopg2.Error as e:
        print(f"[sql] Query failed with database error: {e}")
        return {
            "success": False,
            "error": str(e)
        }
