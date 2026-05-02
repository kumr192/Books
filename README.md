# ClearCast

Upload an M4A audio file. Get back an accurate transcript and a 5th-grade-friendly explanation.

- **Backend:** FastAPI + RQ worker, Whisper API for transcription, Claude Haiku 4.5 for simplification + factual-consistency check.
- **Frontend:** Next.js 15 (App Router) + Tailwind.
- **Deploy:** Railway — three services (`web`, `worker`, `frontend`), Redis plugin, one Volume.

## Repo layout

```
backend/   FastAPI app, RQ worker, pipeline, Dockerfile, railway.json
frontend/  Next.js + Tailwind UI
```

## Local development

Prereqs: Python 3.12, Node 20, `ffmpeg` on PATH, `uv`, a running Redis (`docker run -p 6379:6379 redis`).

```bash
# Backend
cd backend
cp ../.env.example .env       # then edit and add your real keys
uv sync
uv run uvicorn app.main:app --reload --port 8000   # API
uv run rq worker -u $REDIS_URL clearcast           # worker (separate terminal)

# Frontend
cd ../frontend
npm install
BACKEND_URL=http://localhost:8000 npm run dev      # http://localhost:3000
```

Tests: `cd backend && uv run pytest`.

## Deploy to Railway

1. **Create a new Railway project** and connect this repo.
2. **Add the Redis plugin.** It auto-injects `REDIS_URL` into linked services.
3. **Create the `web` service:**
   - Root Directory: `backend`
   - Builder: Dockerfile (auto-detected via `railway.json`)
   - Start Command: leave default (`uvicorn app.main:app --host 0.0.0.0 --port $PORT`)
   - Variables:
     - `OPENAI_API_KEY`
     - `ANTHROPIC_API_KEY`
     - `DATA_DIR=/data`
     - `MAX_UPLOAD_MB=200`
     - `RETENTION_SECONDS=3600`
     - `WHISPER_MODEL=whisper-1`
     - `HAIKU_MODEL=claude-haiku-4-5`
     - `ALLOWED_ORIGINS=${{frontend.RAILWAY_PUBLIC_DOMAIN}}` (set after the frontend exists)
   - Reference variables: `REDIS_URL` from the Redis plugin.
   - Generate a public domain.
4. **Create the `worker` service** from the same repo:
   - Root Directory: `backend`
   - Builder: Dockerfile
   - Start Command: `rq worker -u $REDIS_URL clearcast`
   - Same env vars as `web` (no need for `ALLOWED_ORIGINS`).
   - Attach a 10 GB Volume mounted at `/data`.
5. **Create the `frontend` service:**
   - Root Directory: `frontend`
   - Builder: Nixpacks (auto-detected)
   - Variables: `BACKEND_URL=https://${{web.RAILWAY_PUBLIC_DOMAIN}}`
   - Generate a public domain — this is the URL users hit.
6. **(Optional) Add a Cron service** that runs `python scripts/cleanup.py` every 15 min on the `worker` image to enforce the 1-hour retention policy.

After deploy, hit `https://<frontend>/` and upload a short M4A to verify the pipeline.

## Cost expectation

For a 10-minute audio file:
- Whisper API ~ $0.06
- Claude Haiku 4.5 (simplify + verify) ~ $0.01
- Total: under the $0.10 PRD budget per job.

## Privacy

Uploaded audio and intermediate WAV files are deleted from the worker's Volume immediately after the result is written. The `scripts/cleanup.py` cron sweeps any orphans older than `RETENTION_SECONDS` (default 1 hour). No user data is sent to model training.

## Roadmap (deferred from v1)

- Chunked direct uploads for >100 MB files (Week 4 hardening)
- Selectable reading levels (kid / teen / adult)
- Speaker diarization
- Self-hosted Whisper option (requires GPU)
