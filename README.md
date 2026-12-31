# Job-Agent.v2

Full-Stack-Anwendung für KI-gestütztes Job-Matching auf Basis von **Retrieval-Augmented Generation (RAG)** mit **PostgreSQL**, **`pgvector`**, **FastAPI** und **React (Vite + TypeScript)**.

Vergleicht Stellenanzeigen mit einem hinterlegten Profil bzw. einer eigenen Wissensbasis (`knowledge/*.md`), berechnet semantische Treffer über OpenAI-Embeddings direkt in PostgreSQL und bietet getrennte Modi für Gäste (mit Tageslimit) und Admin (mit Analyse-Historie).

---

## Architektur & Tech-Stack

* **Backend (`Backend/`):** Python 3.13, FastAPI, `psycopg` v3, `pgvector`, OpenAI API (`text-embedding-3-small`)
* **Datenbank:** PostgreSQL 16 mit aktivierter `pgvector`-Extension (`docker-compose.yml` für lokale Entwicklung)
* **Frontend (`Frontend/`):** React, TypeScript, Vite
* **Infrastruktur:** Docker / Docker Compose (lokal), GitHub, Render (Deployment)

### Projektstruktur

```text
Job-Agent.v2/
├── Backend/
│   ├── knowledge/          # Markdown-Wissensbasis (Chunks an '## '-Überschriften)
│   ├── db.py               # PostgreSQL-Verbindung, Schema (init_db), Rate-Limiting & Historie
│   ├── ingest.py           # Liest knowledge/*.md ein, erzeugt Embeddings -> pgvector
│   ├── retrieve.py         # Semantische Vektorsuche per Cosine Distance (<=>)
│   ├── main.py             # FastAPI-Endpoints (Gast- & Admin-Modus)
│   ├── test_api.py         # API-Tests
│   ├── Dockerfile
│   └── requirements.txt
├── Frontend/               # React + TypeScript + Vite Frontend
├── docker-compose.yml      # Lokaler PostgreSQL-16-Container inkl. pgvector
├── .gitignore
└── README.md
```

---

## Features

* **Native Vektorsuche (`pgvector`):** Cosine-Similarity-Abfrage (`1 - (embedding <=> %s::vector)`) direkt in PostgreSQL statt lokaler JSON-Datei.
* **Idempotenter Ingest:** `ingest.py` erzeugt zuerst alle Embeddings im Speicher und aktualisiert die Tabelle `knowledge_chunks` danach transaktional (`TRUNCATE` + `INSERT`).
* **Gast-Modus mit Rate-Limiting:** Maximal 3 Gast-Analysen pro Tag und IP (atomar in PostgreSQL gezählt). Leere Profile werden abgefangen, bevor ein Versuch abgezogen wird.
* **Admin-Modus:** Geschützt über `X-Admin-Key`-Header (`ADMIN_KEY`), ohne Tageslimit und mit gespeicherter Analyse-Historie.

---

