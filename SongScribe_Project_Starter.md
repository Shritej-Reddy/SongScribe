# SongScribe — Full‑Stack Music Transcription (MVP → v1)

> Goal: Upload an audio file (e.g., `.mp3`) **or** paste a video link (e.g., YouTube). The system separates instruments (stems) and produces **per‑instrument transcriptions** (e.g., Guitar track, Piano track), exportable as **MIDI** and **MusicXML**, with a learner‑friendly UI.

---

## 0) What you’re building (in one paragraph)

SongScribe ingests user-provided audio (file upload) or user-provided video link, extracts audio, runs (1) **source separation** to isolate instruments, (2) **per‑stem transcription** to convert audio → note events, then (3) **arrangement/notation formatting** to export to MIDI/MusicXML and render readable sheet/tab on the web. Users can manage projects, re-run jobs, and download/export results.

---

## 1) MVP scope (keep it tight)

### MVP must do
- ✅ Upload `.mp3/.wav/.m4a` (plus other common formats via ffmpeg)  
- ✅ Paste a video URL → server extracts audio  
- ✅ Create a **Project** with one or more **Tracks** (stems)  
- ✅ Separate stems: at minimum **Vocals / Drums / Bass / Other** (or better: Guitar/Piano when possible)  
- ✅ For each stem: run transcription and produce:
  - MIDI (`.mid`)
  - MusicXML (`.musicxml`)
- ✅ Web viewer:
  - Playback + sync cursor
  - Toggle tracks (guitar vs piano vs drums)
  - Download exports

### V1 stretch goals
- Better instrument labeling (guitar vs piano vs strings)
- Guitar TAB generation
- Tempo/beat grid refinement + quantization controls
- “Difficulty level” simplification (beginner → advanced)
- Collaboration + sharing links

---

## 2) Non‑negotiables (practical + legal)

### Performance + cost constraints
- Transcription is compute-heavy. Do it async with a worker queue.
- Store original media + derived outputs in object storage (S3/R2/GCS).

### Rights & safety
- Only process content the user has rights to use (or that’s permitted).  
- If you support YouTube URLs, implement clear user affirmation + rate limiting.

---

## 3) Recommended tech stack

### Frontend
- **Next.js (App Router) + TypeScript**
- **Tailwind + shadcn/ui**
- Audio playback: Web Audio API + `wavesurfer.js` (optional)
- Notation rendering:
  - MusicXML → **OpenSheetMusicDisplay**
  - MIDI visualization: **Tone.js** or a simple piano-roll canvas

### Backend (API)
- **FastAPI (Python)** for API + ML integration (cleanest if your pipeline is Python)
- Auth: **Clerk** or **Auth.js**
- DB: **Postgres** (Neon / Supabase / RDS)
- Cache/Queue: **Redis** (Upstash/Elasticache)

### Workers (async pipeline)
- Python worker: **Celery** (with Redis broker) or **RQ/Arq**
- Media processing: **ffmpeg**
- Separation: **Demucs** (strong baseline)
- Transcription (choose one for MVP):
  - **Basic**: Onsets/frames style models (harder to wire)
  - **Practical**: Start with a proven library/model wrapper you can run locally in a container  
- Export:
  - Use a note-event structure → convert to **MIDI** (pretty_midi / mido)
  - Convert to **MusicXML** (music21 or your own mapper)

### Infra / DevOps
- Docker everywhere (API + worker images)
- Object storage: **S3 / Cloudflare R2 / GCS**
- Deployment:
  - Frontend: **Vercel**
  - API + workers: **Fly.io / Render / ECS / GKE** (pick one)
- Observability: OpenTelemetry + Sentry (later)

---

## 4) High‑level architecture (request → result)

### System components
1. **Web App (Next.js)**
2. **API Service (FastAPI)**
3. **Job Queue (Redis)**
4. **Worker Service (Celery/RQ)**
5. **Object Storage (S3/R2)**
6. **Postgres DB**

### Data flow
1. User uploads file or submits URL
2. API creates `Project` + `Job`, stores input in object storage
3. API enqueues job: `separate_and_transcribe(job_id)`
4. Worker:
   - downloads input from storage
   - ffmpeg normalize → wav
   - separation → stems
   - per-stem transcription → note events
   - export MIDI + MusicXML
   - uploads outputs to storage
   - updates DB status
5. Web app polls job status / uses websocket events
6. Viewer loads MusicXML/MIDI + allows download

---

## 5) Data model (Postgres)

### Tables (minimal)
- **users**
  - id, email, created_at
- **projects**
  - id, user_id, title, created_at
- **media_assets**
  - id, project_id, type (`input|stem|output`), kind (`audio|midi|musicxml`), url, meta(jsonb)
- **jobs**
  - id, project_id, status (`queued|running|failed|done`), progress (0–100), error, created_at, updated_at
- **tracks**
  - id, project_id, name (`guitar`, `piano`, `drums`), confidence, stem_asset_id
- **transcriptions**
  - id, track_id, midi_asset_id, musicxml_asset_id, meta(jsonb)

### Useful indexes
- jobs(project_id, status)
- projects(user_id, created_at)

---

## 6) API design (FastAPI)

### Auth
- `POST /auth/*` handled by provider, API reads JWT

### Projects
- `POST /projects` → create
- `GET /projects` → list
- `GET /projects/:id` → detail (tracks, assets, jobs)

### Upload / URL ingest
- `POST /projects/:id/upload` → returns presigned URL; client uploads directly to storage
- `POST /projects/:id/ingest-url` → stores URL + enqueues audio-extract job

### Jobs
- `POST /projects/:id/transcribe` → enqueue full pipeline
- `GET /jobs/:id` → status/progress + output asset URLs
- (Optional) `GET /jobs/:id/events` → SSE for progress streaming

---

## 7) Worker pipeline (pseudocode)

```text
job: transcribe_project(project_id, input_asset_url)

1) download input → /tmp/input
2) ffmpeg → /tmp/normalized.wav (mono/stereo, 44.1k)
3) stems = demucs_separate(normalized.wav)
4) for stem in stems:
     instrument = classify_instrument(stem)   # optional MVP: label by stem name
     notes = transcribe(stem)
     notes = quantize_to_grid(notes, bpm_estimate)
     midi = notes_to_midi(notes)
     xml  = notes_to_musicxml(notes)
     upload(midi, xml, stem)
     persist track + transcription refs
5) mark job done
```

---

## 8) Repo structure (Cursor-friendly)

```bash
songscribe/
  apps/
    web/                # Next.js
    api/                # FastAPI
    worker/             # Celery/RQ worker + models
  packages/
    shared/             # shared types, zod schemas, utils
  infra/
    docker/             # dockerfiles, compose
    migrations/         # SQL migrations
  docs/
    decisions/          # ADRs (architecture decision records)
  README.md
  docker-compose.yml
```

---

## 9) Local dev setup (first runnable version)

### Requirements
- Docker Desktop
- Node 20+
- Python 3.11+

### `docker-compose.yml` services (MVP)
- postgres
- redis
- api
- worker

### Quick start
```bash
# 1) install web deps
cd apps/web && pnpm i

# 2) start infra + backend
cd ../../
docker compose up --build

# 3) run web locally
cd apps/web && pnpm dev
```

---

## 10) Milestones (don’t skip order)

### Milestone 1 — Skeleton app (1–2 days)
- Next.js pages: Upload, Project list, Project detail
- FastAPI: create/list projects, create job, return job status
- Postgres schema + migrations

### Milestone 2 — Audio ingest (2–3 days)
- Presigned upload to object storage
- ffmpeg normalization in worker
- Store normalized wav

### Milestone 3 — Separation (2–4 days)
- Integrate demucs in worker
- Save stem assets + basic playback UI

### Milestone 4 — Transcription + export (4–10 days)
- Integrate a transcription model pipeline
- Convert note events → MIDI/MusicXML
- Render MusicXML in web viewer

### Milestone 5 — Product polish (ongoing)
- Progress UI, retries, caching
- Better instrument labeling
- Shareable links + rate limiting

---

## 11) Practical product decisions (so you don’t get stuck)

### Instrument separation vs instrument identification
- Separation gives stems. Identification labels stems.
- MVP can label stems by the separator outputs (e.g., “drums/bass/other”) and show those as “tracks”.
- Later: run an instrument classifier to relabel “other” into guitar/piano/etc.

### Guitar tab is a separate problem
- MIDI notes → TAB requires guitar tuning + fret assignment heuristics.
- Keep it out of MVP unless guitar is the only instrument you support.

### Quantization matters
- Raw transcription is messy.
- Provide a simple “Quantize: Off / Light / Strong” UI setting.

---

## 12) What you can reuse right now
You already have an example PDF transcription artifact in this repo context. Use it as a UX reference for how an exported transcription might look and what metadata you want to show (tempo, key, track labeling, etc.).

---

## 13) Next steps (do these today)

1) Create repo with the structure above  
2) Add Docker compose with postgres + redis + api + worker  
3) Implement `POST /projects`, `POST /projects/:id/transcribe`, `GET /jobs/:id`  
4) Make worker run a dummy job (sleep + progress updates)  
5) Wire frontend to show progress and final downloadable placeholder files  

Once that works, swap the dummy worker step with **ffmpeg → demucs**.

---

## Appendix: Environment variables (starter)

### Web (`apps/web/.env.local`)
```bash
NEXT_PUBLIC_API_URL=http://localhost:8000
CLERK_PUBLISHABLE_KEY=...
```

### API (`apps/api/.env`)
```bash
DATABASE_URL=postgresql+psycopg://postgres:postgres@postgres:5432/songscribe
REDIS_URL=redis://redis:6379/0
S3_ENDPOINT=...
S3_BUCKET=...
S3_ACCESS_KEY=...
S3_SECRET_KEY=...
```

### Worker (`apps/worker/.env`)
```bash
DATABASE_URL=...
REDIS_URL=...
S3_ENDPOINT=...
S3_BUCKET=...
MODEL_CACHE_DIR=/models
```
