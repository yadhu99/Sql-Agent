import os
import uuid

import psycopg2
from psycopg2 import sql


def get_pg_connection():
    conn = psycopg2.connect(os.getenv('DATABASE_URL'))
    return conn


def _schema_name(session_id: str) -> str:
    """Build the per-session schema name, rejecting anything that isn't a UUID.

    session_id drives an f-string that used to be interpolated straight into
    DDL/SET search_path — this is the only thing standing between a malicious
    session_id and SQL injection, so keep it strict rather than best-effort.
    """
    uuid.UUID(session_id)  # raises ValueError if not a valid UUID
    return f"session_{session_id.replace('-', '_')}"


def db_connect(session_id: str = None):
    conn = get_pg_connection()
    cursor = conn.cursor()

    if session_id:
        schema_name = _schema_name(session_id)
        cursor.execute(
            sql.SQL("SET search_path TO {}, public").format(sql.Identifier(schema_name))
        )

    return conn, cursor


def create_session_schema(session_id: str):
    schema_name = _schema_name(session_id)
    conn = get_pg_connection()
    cursor = conn.cursor()
    cursor.execute(
        sql.SQL("CREATE SCHEMA IF NOT EXISTS {}").format(sql.Identifier(schema_name))
    )
    conn.commit()
    conn.close()
    return schema_name


def drop_session_schema(session_id: str):
    schema_name = _schema_name(session_id)
    conn = get_pg_connection()
    cursor = conn.cursor()
    cursor.execute(
        sql.SQL("DROP SCHEMA IF EXISTS {} CASCADE").format(sql.Identifier(schema_name))
    )
    conn.commit()
    conn.close()