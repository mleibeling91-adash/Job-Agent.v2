import os
import secrets
from dotenv import load_dotenv
from fastapi import FastAPI, Header, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from openai import OpenAI
from pydantic import BaseModel

load_dotenv()

from db import (
    check_and_increment_usage,
    get_admin_history,
    init_db,
    save_admin_analysis,
)
from retrieve import search

client = OpenAI()


ADMIN_KEY = os.getenv("ADMIN_KEY", "")
init_db()


def is_admin_key(x_admin_key: str | None) -> bool:
    if not ADMIN_KEY or not x_admin_key:
        return False
    return secrets.compare_digest(x_admin_key, ADMIN_KEY)


def get_client_ip(request: Request) -> str:
    forwarded = request.headers.get("x-forwarded-for")
    if forwarded:
        return forwarded.split(",")[0].strip()
    return request.client.host if request.client else "unknown"


app = FastAPI()
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


class AnalyzeRequest(BaseModel):
    profile: str = ""
    job_description: str


class JobAnalysis(BaseModel):
    fit_score: int
    fit_summary: str
    strengths: list[str]
    gaps: list[str]
    interview_questions: list[str]
    cover_letter: str


instructions = """You are an expert technical recruiter with 20 years of hiring experience. Do not heavily penalize missing formal university degrees (Bachelor/Master) if the candidate demonstrates practical full-stack projects, AI integration skills, and strong self-taught momentum. Distinguish clearly between hard technical skill gaps and formal degree requirements. Analyze the candidate's profile against the job description and return: 
1. A realistic fit score (0-100) and a brief fit summary.
2. Strengths to highlight and how to reframe potential weaknesses into strengths.
3. The main skill or experience gaps.
4. Three realistic interview questions specifically targeting those gaps to test and prepare the canditate.
5. A tailored, authentic cover letter draft emphasizing the candidate's strengths and motivation.
6. Write the output in german, in a professional and concise manner, suitable for a hiring manager."""


@app.post("/analyze", response_model=JobAnalysis)
def analyze_job(
    payload: AnalyzeRequest,
    request: Request,
    x_admin_key: str | None = Header(default=None),
):
    admin_mode = is_admin_key(x_admin_key)

    if not admin_mode:
        if not payload.profile.strip():
            raise HTTPException(
                status_code=400,
                detail="Bitte füge ein Profil ein, um die Analyse zu starten.",
            )

        client_ip = get_client_ip(request)
        allowed, _remaining = check_and_increment_usage(client_ip)
        if not allowed:
            raise HTTPException(
                status_code=429,
                detail="Tageslimit erreicht (max. 3 Gast-Analysen pro Tag). Bitte versuche es morgen erneut.",
            )

    if admin_mode and not payload.profile.strip():
        # Admin ohne eigenes Profil -> automatisch meine RAG-Pipeline nutzen
        hits = search(payload.job_description, top_k=5)
        print("\n[RAG] Gefundene Chunks (Admin-Modus):")
        for h in hits:
            print(f"  - {h['score']} | {h['source']} -> {h['section']}")
        candidate_context = "\n\n".join(
            f"[{h['source']} -> {h['section']}]\n{h['text']}" for h in hits
        )
    elif payload.profile.strip():
        # Gast (oder Admin) mit manuell eingefügtem Profil -> genau wie in V1
        candidate_context = payload.profile
    else:
        # Gast ohne Profil -> sauber abweisen
        raise HTTPException(
            status_code=400,
            detail="Bitte füge ein Profil ein, um die Analyse zu starten.",
        )

    response = client.responses.parse(
        model="gpt-6-luna",
        instructions=instructions,
        input=f"""
        CANDIDATE PROFILE:
        {candidate_context}
        
        JOB DESCRIPTION:
        {payload.job_description}
        """,
        text_format=JobAnalysis,
    )

    analysis = response.output_parsed

    if admin_mode:
        save_admin_analysis(
            fit_score=analysis.fit_score,
            job_description=payload.job_description,
            result=analysis.model_dump(),
        )

    return analysis


@app.get("/history")
def read_history(x_admin_key: str | None = Header(default=None)):
    if not is_admin_key(x_admin_key):
        raise HTTPException(status_code=403, detail="Admin-Key erforderlich.")
    return get_admin_history()
