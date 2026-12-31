import { useState } from "react";
import "./App.css";

type JobAnalysis = {
  fit_score: number;
  fit_summary: string;
  strengths: string[];
  gaps: string[];
  interview_questions: string[];
  cover_letter: string;
};

const API_BASE_URL = import.meta.env.VITE_API_URL || "http://127.0.0.1:8000";

function App() {
  const [profile, setProfile] = useState(
    () => localStorage.getItem("job_agent_profile") || ""
  );
  const [jobDescription, setJobDescription] = useState("");
  const [adminKey, setAdminKey] = useState(
    () => localStorage.getItem("job_agent_admin_key") || ""
  );
  const [analysis, setAnalysis] = useState<JobAnalysis | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [copied, setCopied] = useState(false);
  const [adminStatus, setAdminStatus] = useState<"idle" | "ok" | "error">(
    "idle"
  );
  const [checkingAdmin, setCheckingAdmin] = useState(false);

  const handleAnalyze = async () => {
    if (!jobDescription.trim()) {
      setError("Bitte füge eine Stellenanzeige ein.");
      return;
    }

    if (!profile.trim() && !adminKey.trim()) {
      setError(
      "Bitte füge sowohl dein Profil als auch eine Stellenanzeige ein."
      );
      return;
    }

    setLoading(true);
    setError(null);
    setAnalysis(null);
    setCopied(false);

    try {
      const response = await fetch(`${API_BASE_URL}/analyze`, {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
          ...(adminKey.trim() ? { "X-Admin-Key": adminKey.trim() } : {}),
        },
        body: JSON.stringify({
          profile,
          job_description: jobDescription,
        }),
      });

      if (!response.ok) {
        const errData = await response.json().catch(() => null);
        throw new Error(errData?.detail || `Server-Fehler: ${response.status}`);
      }

      const data: JobAnalysis = await response.json();
      setAnalysis(data);
    } catch (err) {
      setError(
        err instanceof Error
          ? err.message
          : "Unbekannter Fehler bei der Anfrage."
      );
    } finally {
      setLoading(false);
    }
  };

  const handleCopyCoverLetter = async () => {
    if (!analysis) return;
    await navigator.clipboard.writeText(analysis.cover_letter);
    setCopied(true);
    setTimeout(() => setCopied(false), 2000);
  };

  const handleVerifyAdmin = async () => {
    if (!adminKey.trim()) {
      setAdminStatus("idle");
      return;
    }

    setCheckingAdmin(true);
    try {
      const response = await fetch(`${API_BASE_URL}/history`, {
        headers: {
          "X-Admin-Key": adminKey.trim(),
        },
      });
      setAdminStatus(response.ok ? "ok" : "error");
    } catch {
      setAdminStatus("error");
    } finally {
      setCheckingAdmin(false);
    }
  };

  const getScoreTheme = (score: number) => {
    if (score >= 70) return { text: "score-green", fill: "fill-green" };
    if (score >= 45) return { text: "score-amber", fill: "fill-amber" };
    return { text: "score-red", fill: "fill-red" };
  };

  const scoreTheme = analysis ? getScoreTheme(analysis.fit_score) : null;

  return (
    <main className="app-shell">
      <header className="hero">
        <span className="hero-badge">AI Career Copilot</span>
        <h1>Job-Agent.v2</h1>
        <p>
          Profil & Stellenanzeige einfügen – und in Sekunden Fit-Score,
          Stärken, Lücken, Interview-Fragen und Anschreiben bekommen.
        </p>
      </header>

      <section className="input-grid">
        <div className="card">
          <label className="field-label" htmlFor="profile">
            <span>Dein Profil</span>
            <span className="field-hint">
              {adminStatus === "ok"
                ? "Optional im Admin-Modus (nutzt RAG)"
                : "Skills, Projekte & Erfahrung"}
            </span>
          </label>
          <textarea
            id="profile"
            className="textarea"
            value={profile}
            onChange={(e) => {
              setProfile(e.target.value);
              localStorage.setItem("job_agent_profile", e.target.value);
            }}
            placeholder={
              adminStatus === "ok"
              ? "Leer lassen, um automatisch dein RAG-Profil zu nutzen..."
              : "Füge hier dein Profil ein..."
            }
          />
        </div>

        <div className="card">
          <label className="field-label" htmlFor="job">
            <span>Stellenanzeige</span>
            <span className="field-hint">Anforderungen & Aufgaben</span>
          </label>
          <textarea
            id="job"
            className="textarea"
            value={jobDescription}
            onChange={(e) => setJobDescription(e.target.value)}
            placeholder="Kopiere hier den Text der Stellenanzeige rein..."
          />
        </div>
      </section>

      <form
        onSubmit={(e) => {
          e.preventDefault();
          handleVerifyAdmin();
        }}
        style={{
          display: "flex",
          flexDirection: "column",
          alignItems: "center",
          gap: "0.45rem",
          marginBottom: "1rem",
        }}
      >
        <div
          style={{
            display: "flex",
            gap: "0.5rem",
            justifyContent: "center",
            flexWrap: "wrap",
            width: "min(100%, 420px)",
          }}
        >
          <input
            type="password"
            value={adminKey}
            onChange={(e) => {
              setAdminKey(e.target.value);
              setAdminStatus("idle");
              localStorage.setItem("job_agent_admin_key", e.target.value);
            }}
            placeholder="Admin-Key (Enter zum Prüfen)"
            style={{
              flex: "1 1 240px",
              padding: "0.6rem 1rem",
              borderRadius: "10px",
              border:
                adminStatus === "ok"
                  ? "1px solid #22c55e"
                  : adminStatus === "error"
                    ? "1px solid #ef4444"
                    : "1px solid rgba(255, 255, 255, 0.14)",
              background: "rgba(7, 10, 19, 0.72)",
              color: "#f1f5f9",
              fontSize: "0.88rem",
              textAlign: "center",
            }}
          />
          <button
            type="submit"
            className="btn-copy"
            disabled={checkingAdmin}
            style={{ padding: "0.6rem 1rem" }}
          >
            {checkingAdmin ? "Prüfe..." : "Prüfen"}
          </button>
        </div>

        {adminStatus === "ok" && (
          <span
            style={{ color: "#4ade80", fontSize: "0.84rem", fontWeight: 600 }}
          >
            Admin-Modus aktiv – RAG-Profil & unbegrenzte Analysen freigeschaltet
          </span>
        )}
        {adminStatus === "error" && (
          <span
            style={{ color: "#f87171", fontSize: "0.84rem", fontWeight: 600 }}
          >
            Admin-Key falsch oder Backend nicht erreichbar
          </span>
        )}
      </form>

      <div className="actions">
        <button
          className="btn-primary"
          onClick={handleAnalyze}
          disabled={loading}
        >
          {loading && <span className="spinner" />}
          {loading ? "Analysiere..." : "Stelle analysieren"}
        </button>
      </div>

      {error && <div className="error-box">Fehler: {error}</div>}

      {analysis && scoreTheme && (
        <section className="results">
          <div className="card">
            <div className="score-header">
              <h2 className="score-title">Fit-Bewertung</h2>
              <span className={`score-pill ${scoreTheme.text}`}>
                {analysis.fit_score} / 100
              </span>
            </div>
            <div className="progress-track">
              <div
                className={`progress-fill ${scoreTheme.fill}`}
                style={{
                  width: `${Math.max(0, Math.min(100, analysis.fit_score))}%`,
                }}
              />
            </div>
            <p className="summary-text">{analysis.fit_summary}</p>
          </div>

          <div className="details-grid">
            <div className="card">
              <h3 className="section-heading">Stärken</h3>
              <ul className="clean-list list-strengths">
                {analysis.strengths.map((item, i) => (
                  <li key={i}>{item}</li>
                ))}
              </ul>
            </div>

            <div className="card">
              <h3 className="section-heading">Lücken & Fokusfelder</h3>
              <ul className="clean-list list-gaps">
                {analysis.gaps.map((item, i) => (
                  <li key={i}>{item}</li>
                ))}
              </ul>
            </div>
          </div>

          <div className="card">
            <h3 className="section-heading">Gezielte Interview-Fragen</h3>
            <ul className="clean-list">
              {analysis.interview_questions.map((q, i) => (
                <li key={i}>{q}</li>
              ))}
            </ul>
          </div>

          <div className="card">
            <div className="cover-header">
              <h3 className="section-heading" style={{ margin: 0 }}>
                Anschreiben-Entwurf
              </h3>
              <button className="btn-copy" onClick={handleCopyCoverLetter}>
                {copied ? "Kopiert!" : "Anschreiben kopieren"}
              </button>
            </div>
            <div className="cover-body">{analysis.cover_letter}</div>
          </div>
        </section>
      )}
    </main>
  );
}

export default App;