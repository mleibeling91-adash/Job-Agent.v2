import os
from datetime import date, datetime, timezone

import psycopg
from pgvector.psycopg import register_vector
from psycopg.rows import dict_row
from psycopg.types.json import Jsonb

DATABASE_URL = os.getenv(
    "DATABASE_URL",
)
if not DATABASE_URL:
    raise RuntimeError("DATABASE_URL fehlt in der backend/.env")
DAILY_GUEST_LIMIT = 3


def get_connection() -> psycopg.Connection:
    return psycopg.connect(DATABASE_URL, row_factory=dict_row)


def init_db() -> None:
    with get_connection() as conn:
        conn.execute("CREATE EXTENSION IF NOT EXISTS vector")
        register_vector(conn)

        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS usage_limits (
                ip TEXT NOT NULL,
                day DATE NOT NULL,
                count INTEGER NOT NULL DEFAULT 0,
                PRIMARY KEY (ip, day)
            )
            """
        )
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS admin_analyses (
                id SERIAL PRIMARY KEY,
                created_at TIMESTAMPTZ NOT NULL,
                fit_score INTEGER NOT NULL,
                job_description TEXT NOT NULL,
                result_json JSONB NOT NULL
            )
            """
        )
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS knowledge_chunks (
                id SERIAL PRIMARY KEY,
                source TEXT NOT NULL,
                section TEXT NOT NULL,
                text TEXT NOT NULL,
                embedding VECTOR(1536) NOT NULL
            )
            """
        )


def check_and_increment_usage(ip: str) -> tuple[bool, int]:
    """Prüft das Tageslimit für Gäste und erhöht den Zähler atomar bei Erfolg."""
    today = date.today()
    with get_connection() as conn:
        row = conn.execute(
            """
            INSERT INTO usage_limits (ip, day, count)
            VALUES (%s, %s, 1)
            ON CONFLICT (ip, day) DO UPDATE
                SET count = usage_limits.count + 1
                WHERE usage_limits.count < %s
            RETURNING count
            """,
            (ip, today, DAILY_GUEST_LIMIT),
        ).fetchone()

        if row is None:
            return False, 0

        remaining = DAILY_GUEST_LIMIT - row["count"]
        return True, remaining


def save_admin_analysis(fit_score: int, job_description: str, result: dict) -> None:
    """Speichert Analysen ausschließlich für Admin-Requests."""
    created_at = datetime.now(timezone.utc)
    with get_connection() as conn:
        conn.execute(
            """
            INSERT INTO admin_analyses (created_at, fit_score, job_description, result_json)
            VALUES (%s, %s, %s, %s)
            """,
            (created_at, fit_score, job_description, Jsonb(result)),
        )


def get_admin_history(limit: int = 20) -> list[dict]:
    with get_connection() as conn:
        rows = conn.execute(
            """
            SELECT id, created_at, fit_score, job_description, result_json
            FROM admin_analyses
            ORDER BY id DESC
            LIMIT %s
            """,
            (limit,),
        ).fetchall()

    return [
        {
            "id": row["id"],
            "created_at": row["created_at"].isoformat(),
            "fit_score": row["fit_score"],
            "job_description": row["job_description"],
            "result": row["result_json"],
        }
        for row in rows
    ]
