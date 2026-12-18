# RepoMind AI — Deployment Guide

> Preparation only: nothing is deployed by these files until **you**
> connect a hosting account and press deploy. Secrets never go in this repo.

## Architecture

```text
Browser ──► Frontend (static Vite build, nginx) ──► Backend (FastAPI, Docker)
              VITE_API_BASE baked at build              │  GROQ_API_KEY (secret)
                                                      ├──► Qdrant Cloud OR embedded /app/vector_db (volume)
                                                      └──► Sentence-Transformers model (downloaded on first use, CPU)
```

## Hard requirements learned the hard way

| Requirement | Why |
|---|---|
| **Python 3.14** | `backend/requirements.txt` pins (e.g. `numpy==2.5.2`) need Python ≥ 3.12. A 3.11 venv fails the whole pip install. The Dockerfile pins `python:3.14-slim`. |
| **`git` binary in the backend image** | Repository cloning (GitPython) and commit-hash lookup shell out to `git`. Included in the Dockerfile. |
| **Large backend image / RAM** | `torch` + `sentence-transformers` are big. Expect a multi-GB image and at least ~1–2 GB RAM; the embedding model loads on first indexing and is CPU-bound. |
| **`VITE_API_BASE` must be set at frontend build time** | Vite bakes env vars into the JS. Changing it later requires a rebuild/redeploy of the frontend. |
| **Persistent vector storage** | Embedded Qdrant in `vector_db/` dies with the container filesystem. Use a volume (compose/Render disk) or Qdrant Cloud. |
| **Windows Smart App Control** | Blocks the unsigned Tree-sitter native module (`_native.pyd`) on this dev PC. Irrelevant on Linux hosts. Locally: either disabled SAC (current choice) or run the backend in Docker/WSL. |

## Environment variables

Backend (see `backend/.env.example`):

| Variable | Required | Notes |
|---|---|---|
| `GROQ_API_KEY` | Yes for AI answers | Server-side only. Never duplicate with a `VITE_` prefix. |
| `QDRANT_URL` + `QDRANT_API_KEY` | Optional | Set both to use Qdrant Cloud; leave blank for embedded local Qdrant. |
| `QDRANT_PATH` | Optional | Embedded store folder. Default `vector_db` (relative to backend working dir). Docker compose sets `/app/vector_db`. |
| `PORT` | Auto on hosts | Dockerfile CMD already uses `${PORT:-8000}`. |

Frontend (see `frontend/.env.example`):

| Variable | Required | Notes |
|---|---|---|
| `VITE_API_BASE` | Production only | Public backend URL, e.g. `https://repomind-backend.onrender.com`. Local default `http://127.0.0.1:8000` needs no file. |

## Option A — Docker Compose (local demo / any Docker host)

```bash
docker compose up --build
# Frontend  http://localhost:5173
# Backend   http://localhost:8000/health
```

- Vectors persist in the `qdrant_data` volume; cloned repos in `backend_repositories`.
- Put real secrets in `backend/.env` (gitignored) before building.
- First indexing downloads the embedding model into the container — allow a few minutes.

## Option B — Render Blueprint (`render.yaml` in this repo)

1. Push this repo to GitHub (you already have `Repo_Mind_AI`).
2. Render Dashboard → New → Blueprint → select the repo. Review the plan first.
3. Set `GROQ_API_KEY` in the backend service env (dashboard only).
4. Persistence (default in `render.yaml`): **Qdrant Cloud (free tier)** — create a cluster at cloud.qdrant.io and set `QDRANT_URL` + `QDRANT_API_KEY` on the backend service. (Paid alternative: uncomment the `disk:` block in `render.yaml`, mount `/app/vector_db`, and leave `QDRANT_URL` blank.)
5. After both service URLs exist (e.g. `https://repomind-backend.onrender.com` and `https://repomind-frontend.onrender.com`): set backend `FRONTEND_ORIGIN` to the frontend URL, set frontend `VITE_API_BASE` to the backend URL, then redeploy both (frontend env vars are build-time!).
6. Verify: open the frontend URL → header pill should turn green “Backend Connected”; then analyze a small repo.

The frontend Docker image (`frontend/Dockerfile` + `nginx.conf`) works on any Docker host too — pass `--build-arg VITE_API_BASE=https://YOUR-BACKEND`.

## Option C — Split hosting (common free route)

- Frontend: Vercel / Netlify / Render Static — build `npm run build`, publish `dist`, env `VITE_API_BASE`.
- Backend: Render / Railway / Fly.io container — Dockerfile in `backend/`, env `GROQ_API_KEY` (+ Qdrant Cloud vars).
- Remember CORS: set the backend env var `FRONTEND_ORIGIN` to your exact deployed frontend URL (no trailing slash). Localhost origins are always allowed for development.

## Verify before presenting

```powershell
# 1) Backend tests (stop the dev server first — embedded Qdrant is single-process)
.\backend\venv\Scripts\python.exe -m unittest discover -s backend\tests -t backend -v

# 2) Frontend checks
cd frontend
npm run lint
npm run build

# 3) Live health
curl http://127.0.0.1:8000/health     # local backend
```

## Known limitations / next phase (not in this deployment prep)

- **No user accounts yet.** History lives in browser `localStorage`. Real auth needs a database (users table), password hashing, and sessions/JWT — designed as a separate phase, not bolted onto deployment weekend.
- **Re-indexing is full** every “Analyze” (existing backend behavior): no incremental/background jobs.
- **Ask/Search share one backend endpoint** (`/repository/search`); chat follow-up memory and streaming answers would be backend extensions.
- **CORS origins** come from `FRONTEND_ORIGIN` plus localhost — set it to your exact deployed frontend URL, or browsers will block API calls.

## Troubleshooting

- `ModuleNotFoundError: sentence_transformers` → venv built with wrong Python; rebuild with 3.14 (`py -3.14 -m venv backend\venv`).
- `ImportError: DLL load failed ... Application Control policy` → Windows Smart App Control blocking Tree-sitter’s native module (local only).
- Frontend stuck on “Backend Offline” in production → `VITE_API_BASE` wrong or frontend not rebuilt after setting it; check the backend `/health` URL in a browser first.
- Vectors gone after restart → you are on ephemeral storage; mount the volume or switch to Qdrant Cloud.
