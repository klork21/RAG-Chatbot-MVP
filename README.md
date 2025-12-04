# RAG Chatbot MVP

Production-ready minimum viable product for a Retrieval-Augmented Generation (RAG) chatbot. The stack combines a FastAPI backend, Qdrant vector storage, and a Next.js 14 frontend, all wired together with Docker Compose for one-command startup.

## Key Features
- **FastAPI backend** with JWT auth, admin endpoints, ingestion pipeline, and streaming chat responses.
- **Document pipeline** that extracts text, chunks content, generates embeddings with OpenAI (or Azure OpenAI), and stores them in Qdrant.
- **Next.js frontend** (App Router) with login, file upload, chat, and admin dashboards.
- **Docker-first workflow**: backend, frontend, and Qdrant run with `docker compose up --build` using the bundled configuration.
- **Configurable providers** through `.env` values (OpenAI vs. Azure OpenAI, custom chunk sizes, optional API key access control).

## Architecture Overview
```
┌────────────┐      ┌───────────┐      ┌──────────────┐
│ Next.js UI │ ---> │ FastAPI   │ ---> │ Qdrant        │
│ (App Router│ <--- │ backend   │ <--- │ Vector DB     │
│  Tailwind) │      │ services  │      │ (5444 exposed)│
└────────────┘      └───────────┘      └──────────────┘
       │                    │
       │ uploads/auth/chat  │
       ▼                    ▼
  Local storage        OpenAI / Azure
  (./storage)          Embeddings + LLM
```

## Prerequisites
- Docker Desktop (or any Docker Engine + Compose v2)
- Node.js / Python are optional for local dev outside Docker (project ships with `.venv` / `node_modules`, but containers handle installs for you)

## Environment Configuration
1. Copy `.env.example` to `.env` and fill in secrets (at minimum `OPENAI_API_KEY`, `JWT_SECRET`, and admin credentials). All backend settings are documented in `.env.example`.
2. Copy `frontend/.env.local.example` to `frontend/.env.local` if you plan to run `npm run dev`. Inside Docker the build arg already points to `http://backend:8000`; the example uses `http://localhost:8010` for host access.

> **Port note:** The backend container listens on 8000 internally but is published as `http://localhost:8010` on the host (see `docker-compose.yml`). Frontend is on `http://localhost:3000`. Qdrant UI is on `http://localhost:5444`.

## Run with Docker (recommended)
```powershell
cd C:\RAG-Chatbot-MVP
# Stop any prior run (optional but clean)
docker compose down
# Build fresh images and start all services
docker compose up --build
```

Once the containers are ready:
- Visit `http://localhost:3000` for the UI.
- API base URL: `http://localhost:8010`.
- Qdrant dashboard: `http://localhost:5444/dashboard`.

Add `-d` to run detached. Use `docker compose logs -f backend` for backend logs.

## Local Development (optional)
Backend:
```powershell
cd backend
python -m venv .venv
.\.venv\Scripts\activate
pip install -r requirements.txt
uvicorn backend.main:app --reload --port 8000
```
Frontend:
```powershell
cd frontend
npm install
npm run dev
```
Set `NEXT_PUBLIC_BACKEND_URL=http://localhost:8000` in `frontend/.env.local` if the backend also runs locally.

## Testing
```powershell
cd backend
pytest
```
The test suite currently covers the healthcheck and can be extended for routers/services.

## Project Structure
```
backend/
  Dockerfile
  main.py
  routers/ (auth, upload, search, chat, admin, embed)
  services/ (config, auth, llm client, chunker, extractor, rag pipeline, qdrant client)
  dependencies.py
  schemas.py
frontend/
  app/ (App Router pages: page.tsx, chat, admin, upload)
  components/ (ChatWindow, UploadForm, AdminDashboard, Auth UI, etc.)
  utils/ (API helpers, auth context)
  Dockerfile
storage/
  uploads/ (mounted volume for raw files)
  documents.json manifest (tracked via env var)
docker-compose.yml
.env.example / frontend/.env.local.example
```

## API Surface Snapshot
- `POST /auth/token` – obtain JWT via admin credentials
- `POST /upload` – authenticated file upload + ingestion pipeline trigger
- `GET /search` – semantic search results with metadata
- `POST /chat` – conversational responses streamed from the LLM using retrieved context
- `GET /admin/documents` – list ingested documents; other admin utilities for housekeeping

Each endpoint is protected by JWT plus optional `X-API-Key` (comma-separated keys via `API_KEYS`).

## Deployment Notes
- For production, provide persistent volumes for `storage/` and Qdrant, rotate secrets, and wire up HTTPS (e.g., reverse proxy in front of frontend + backend).
- Azure OpenAI: set `USE_AZURE_OPENAI=true` and fill the Azure env variables; embeddings and chat automatically switch clients.
- Scaling: FastAPI container is ready for gunicorn/uvicorn workers; Qdrant can be swapped for a managed instance by updating `QDRANT_URL`.

## Troubleshooting
- Backend fails with `SettingsError: error parsing env var "api_keys"`: ensure `API_KEYS` is either blank or comma-separated values (no JSON).
- Ports already in use: adjust host bindings in `docker-compose.yml` (e.g., change `8010:8000`).
- File uploads not persisting: confirm `./storage` exists and Compose binds it; Windows users may need to allow file-sharing for that path in Docker Desktop.

## Roadmap Ideas
- Add automated ingestion scheduler and chunk-level metadata editing.
- Extend the frontend with usage analytics and chat history.
- Wire integration tests and tracing (OpenTelemetry) for observability.

## Portfolio Publishing Checklist
- **Scrub secrets**: keep `.env`, `frontend/.env.local`, and anything under `storage/uploads/` out of git (the provided `.gitignore` already excludes them).
- **Regenerate assets**: run `docker compose up --build` once before recording demos so the README instructions stay accurate.
- **Showcase the result**: capture screenshots or a screen recording of login → upload → chat, then link it in the README or your CV.
- **Document ownership**: update this README’s top paragraph (or add a short "About" section) with your name/contact so recruiters associate the repo with you.

## Quick GitHub Setup
```powershell
cd C:\RAG-Chatbot-MVP
git init
git add .
git commit -m "feat: publish RAG chatbot mvp"
git branch -M main
git remote add origin https://github.com/<your-username>/rag-chatbot-mvp.git
git push -u origin main
```
After the first push, create GitHub Issues/Projects to track future roadmap items and pin the repo on your profile.

## License
This project is released under the [MIT License](LICENSE). Feel free to reuse the code in personal or professional contexts—just keep the copyright notice and license text in derivative work.

---
This README reflects the current MVP state (Dockerized, tested backend, modern frontend, vector DB integration) and should give recruiters or collaborators a quick path to run the project.
