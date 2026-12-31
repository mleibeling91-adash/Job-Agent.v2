import os
from dotenv import load_dotenv
from openai import OpenAI
from pgvector.psycopg import register_vector

load_dotenv()

from db import get_connection

EMBEDDING_MODEL = "text-embedding-3-small"
client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))


def search(query: str, top_k: int = 3) -> list[dict]:
    """Findet die top_k passendsten Chunks direkt per pgvector in PostgreSQL."""
    response = client.embeddings.create(
        model=EMBEDDING_MODEL,
        input=query,
    )
    query_vec = response.data[0].embedding

    with get_connection() as conn:
        register_vector(conn)
        rows = conn.execute(
            """
            SELECT
                source,
                section,
                text,
                1 - (embedding <=> %s::vector) AS score
            FROM knowledge_chunks
            ORDER BY embedding <=> %s::vector
            LIMIT %s
            """,
            (query_vec, query_vec, top_k),
        ).fetchall()

    return [
        {
            "score": round(float(row["score"]), 4),
            "source": row["source"],
            "section": row["section"],
            "text": row["text"],
        }
        for row in rows
    ]


if __name__ == "__main__":
    test_query = "Erfahrung mit Kundenberatung, Aufmaß, Projektplanung und Baustellenkoordination"
    print(f"\nSuchanfrage: '{test_query}'\n")
    print("=" * 60)

    for rank, hit in enumerate(search(test_query, top_k=3), start=1):
        preview = hit["text"][:150].replace("\n", " ")
        print(f"#{rank} | Score: {hit['score']} | {hit['source']} -> {hit['section']}")
        print(f"    {preview}...")
        print("-" * 60)
