import os
from pathlib import Path
from dotenv import load_dotenv
from openai import OpenAI
from pgvector.psycopg import register_vector

load_dotenv()

from db import get_connection, init_db

KNOWLEDGE_DIR = Path(__file__).parent / "knowledge"
EMBEDDING_MODEL = "text-embedding-3-small"

client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))


def split_markdown_by_sections(text: str, filename: str) -> list[dict]:
    """Zerlegt einen Markdown-Text an jeder '## '-Überschrift in einzelne Chunks."""
    chunks = []
    current_section = "Intro"
    current_lines = []

    for line in text.splitlines():
        if line.startswith("## "):
            content = "\n".join(current_lines).strip()
            if content:
                chunks.append(
                    {
                        "source": filename,
                        "section": current_section,
                        "text": content,
                    }
                )
            current_section = line.replace("## ", "").strip()
            current_lines = [line]
        else:
            current_lines.append(line)

    content = "\n".join(current_lines).strip()
    if content:
        chunks.append(
            {
                "source": filename,
                "section": current_section,
                "text": content,
            }
        )

    return chunks


def load_all_chunks() -> list[dict]:
    """Liest alle .md-Dateien im knowledge-Ordner ein und sammelt alle Chunks."""
    all_chunks = []

    for md_file in sorted(KNOWLEDGE_DIR.glob("*.md")):
        raw_text = md_file.read_text(encoding="utf-8")
        file_chunks = split_markdown_by_sections(raw_text, md_file.name)
        all_chunks.extend(file_chunks)

    return all_chunks


def embed_text(text: str) -> list[float]:
    """Wandelt einen Text über die OpenAI-API in einen Zahlenvektor um."""
    response = client.embeddings.create(
        model=EMBEDDING_MODEL,
        input=text,
    )
    return response.data[0].embedding


def build_index() -> None:
    """Erzeugt für alle Chunks Embeddings und speichert sie in PostgreSQL (pgvector)."""
    init_db()
    chunks = load_all_chunks()
    print(f"Erzeuge Embeddings für {len(chunks)} Chunks mit {EMBEDDING_MODEL}...")

    indexed_chunks = []
    for i, chunk in enumerate(chunks, start=1):
        vector = embed_text(chunk["text"])
        indexed_chunks.append(
            (
                chunk["source"],
                chunk["section"],
                chunk["text"],
                vector,
            )
        )
        print(
            f"  [{i}/{len(chunks)}] {chunk['source']} -> {chunk['section']} ({len(vector)} Zahlen)"
        )

    with get_connection() as conn:
        register_vector(conn)
        conn.execute("TRUNCATE TABLE knowledge_chunks RESTART IDENTITY")
        with conn.cursor() as cur:
            cur.executemany(
                """
                INSERT INTO knowledge_chunks (source, section, text, embedding)
                VALUES (%s, %s, %s, %s)
                """,
                indexed_chunks,
            )

    print(f"\nFertig! {len(indexed_chunks)} Chunks in PostgreSQL gespeichert.")


if __name__ == "__main__":
    build_index()
