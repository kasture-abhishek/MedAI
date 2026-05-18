"""
MedAI — FastAPI Backend
Rare Disease Prediction & Drug Intelligence System

Endpoints:
  GET  /              → serves index.html (the frontend)
  GET  /health        → DB stats + readiness check
  POST /predict       → RAG differential diagnosis
  GET  /diseases/{dept} → list all diseases for a department
"""
import sys
from pathlib import Path
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from contextlib import asynccontextmanager

# Add backend directory to Python path for imports
BACKEND_DIR = Path(__file__).parent
sys.path.insert(0, str(BACKEND_DIR))

import database
import rag_engine
from models import DiagnosisRequest, DiagnosisResponse, DiseaseMatch, QueryInfo

# ── Paths ──────────────────────────────────────────────────────────────────────
ROOT_DIR   = Path(__file__).parent.parent   # rare-disease-finder/
INDEX_HTML = ROOT_DIR / "index.html"

DEPT_DB_NAMES = {
    "ortho":  "RARE_DISEASE_DATABASE.xlsx",
    "gastro": "gi diseases reference.xlsx",
    "md":     "GYNECOLOGY_DATABASE_v2.xlsx",
}


# ── Startup / Shutdown ─────────────────────────────────────────────────────────
@asynccontextmanager
async def lifespan(app: FastAPI):
    print("[MedAI] Loading disease databases from xlsx files...")
    counts = database.load_all_databases()
    print("[MedAI] Initialising TF-IDF RAG engine...")
    rag_engine.initialise()
    print(f"[MedAI] ✅ Ready — {counts['ortho']} ortho / {counts['gastro']} gastro / {counts['md']} gyneco diseases loaded.")
    yield
    print("[MedAI] Shutting down.")


# ── App ────────────────────────────────────────────────────────────────────────
app = FastAPI(
    title="MedAI — Rare Disease Prediction API",
    description="RAG-based differential diagnosis grounded in 3 xlsx disease databases (76 diseases).",
    version="1.0.0",
    lifespan=lifespan,
)

# CORS — allow the local file:// frontend and any localhost port
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["GET", "POST", "OPTIONS"],
    allow_headers=["*"],
)


# ── Routes ─────────────────────────────────────────────────────────────────────

@app.get("/", include_in_schema=False)
async def serve_frontend():
    """Serve the MedAI frontend (index.html)."""
    if not INDEX_HTML.exists():
        raise HTTPException(status_code=404, detail="Frontend index.html not found.")
    return FileResponse(str(INDEX_HTML), media_type="text/html")


@app.get("/health")
async def health_check():
    """Database stats and readiness check."""
    stats = database.get_db_stats()
    return {
        "status": "ok",
        "version": "1.0.0",
        "databases": stats,
        "engine": "TF-IDF Cosine Similarity (sklearn)",
        "departments": list(DEPT_DB_NAMES.keys()),
    }


@app.post("/predict", response_model=DiagnosisResponse)
async def predict(req: DiagnosisRequest):
    """
    Run RAG differential diagnosis.
    Returns top-3 disease matches with confidence scores,
    confirmatory tests, and drug profiles — all grounded in xlsx databases.
    """
    dept = req.department.lower()
    if dept not in DEPT_DB_NAMES:
        raise HTTPException(
            status_code=400,
            detail=f"Unknown department '{dept}'. Valid: {list(DEPT_DB_NAMES.keys())}"
        )

    # Validate at least s1 is provided
    if not req.s1 or not req.s1.strip():
        raise HTTPException(
            status_code=422,
            detail="At least 1st line symptoms (s1) must be provided."
        )

    result = rag_engine.match_symptoms(
        dept=dept,
        s1=req.s1,
        s2=req.s2 or "",
        s3=req.s3 or "",
        age=req.age,
        gender=req.gender,
        top_k=3,
    )

    matches = [DiseaseMatch(**m) for m in result["matches"]]

    return DiagnosisResponse(
        query_info=QueryInfo(
            dept=dept,
            total_searched=result["total_searched"],
            latency_ms=result["latency_ms"],
            database_source=DEPT_DB_NAMES[dept],
        ),
        top_matches=matches,
    )


@app.get("/diseases/{dept}")
async def list_diseases(dept: str):
    """List all diseases for a given department."""
    dept = dept.lower()
    if dept not in DEPT_DB_NAMES:
        raise HTTPException(status_code=400, detail=f"Unknown department: {dept}")

    records = database.get_diseases(dept)
    return {
        "dept": dept,
        "database": DEPT_DB_NAMES[dept],
        "count": len(records),
        "diseases": [
            {
                "disease_name": r.disease_name,
                "category": r.category,
                "age_group": r.age_group,
            }
            for r in records
        ],
    }
