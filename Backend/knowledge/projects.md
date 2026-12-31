# Portfolio Projects

## AI Job-Agent v1 (Full-Stack, Live Deployed)
- Live Demo: https://job-agent-v1-1.onrender.com
- Stack: Python, FastAPI, Uvicorn, Pydantic (Structured Outputs), OpenAI API, React, TypeScript, Vite, SQLite, Render
- Architecture & Features:
  - Decoupled full-stack architecture with separate FastAPI backend (Render Web Service) and React/TypeScript frontend (Render Static Site) connected via configured CORS policies.
  - Uses OpenAI Structured Outputs (`responses.parse` / Pydantic) to analyze job descriptions, compute deterministic fit scores (0–100), highlight strengths vs. skill gaps, generate targeted interview questions, and draft tailored German cover letters.
  - Includes SQLite-backed usage tracking, IP-based rate limiting for public guests, and admin-key authentication for unlimited internal usage.
  - End-to-end production workflow with Git/GitHub, `.env` secret management, and automatic deployments on commit.

## AI Job-Agent v2 (RAG Upgrade – In Development)
- Repo: https://github.com/mleibeling91-adash/job-agent.v2
- Planned Stack: FastAPI, React/TypeScript, OpenAI API, PostgreSQL (`pgvector`), Docker
- Goal: Upgrade from a static profile prompt to a Retrieval-Augmented Generation (RAG) pipeline with structured local knowledge chunks (`Backend/knowledge/`), embeddings, and persistent vector search for higher matching accuracy and transparent source attribution.

## Paradise Nursery (`e-plant-shopping`)
- Stack: React, Redux, Vite, HTML5, CSS3, GitHub Pages
- Summary: Interactive e-commerce shopping application built during the IBM Front-End React course with Redux state management for cart logic, deployed live on GitHub Pages (awarded bonus credit for code quality).

## Conference Expense Planner
- Stack: React, Vite, JavaScript, CSS3
- Summary: Interactive React frontend application for budgeting and conference expense calculation built as part of the IBM Full Stack Developer path.

## Planned 2027 Project: Construction Material Estimation App
- Concept: Combines domain expertise from construction/renovation with Vision API image analysis and manual room dimensions to estimate material quantities (tiles, adhesive, plaster, drywall) as a practical AI Solution project.