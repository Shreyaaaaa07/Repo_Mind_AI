import os

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.routers.repository import router as repository_router


app = FastAPI(
    title="RepoMind AI",
    description="AI-powered repository intelligence",
    version="1.0.0"
)


# ==================================================
# CORS
# ==================================================

allowed_origins = [
    "http://localhost:5173",
    "http://127.0.0.1:5173",
]

# Deployed frontend origin (exact URL, no trailing slash), set in production.
frontend_origin = os.getenv("FRONTEND_ORIGIN")
if frontend_origin:
    allowed_origins.append(frontend_origin)

app.add_middleware(
    CORSMiddleware,
    allow_origins=allowed_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ==================================================
# ROUTER
# ==================================================

app.include_router(repository_router)


# ==================================================
# ROOT
# ==================================================

@app.get("/")
def root():
    return {
        "success": True,
        "message": "RepoMind AI backend is running"
    }


@app.get("/health")
def health():
    return {
        "success": True,
        "status": "ok"
    }