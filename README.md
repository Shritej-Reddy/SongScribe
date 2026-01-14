# SongScribe

> Upload an audio file or paste a video link. The system separates instruments (stems) and produces per-instrument transcriptions, exportable as MIDI and MusicXML, with a learner-friendly UI.

## Architecture

SongScribe is a full-stack music transcription application built with:

- **Frontend**: Next.js (App Router) + TypeScript + Tailwind + shadcn/ui
- **Backend**: FastAPI (Python)
- **Worker**: Celery/RQ with Python
- **Database**: PostgreSQL
- **Queue**: Redis
- **Storage**: S3/R2/GCS

## Project Structure

```
songscribe/
  apps/
    web/                # Next.js frontend
    api/                # FastAPI backend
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

## Quick Start

### Prerequisites

- Docker Desktop
- Node 20+
- Python 3.11+

### Local Development

1. **Install web dependencies:**
   ```bash
   cd apps/web && pnpm i
   ```

2. **Start infrastructure and backend:**
   ```bash
   cd ../../
   docker compose up --build
   ```

3. **Run web locally:**
   ```bash
   cd apps/web && pnpm dev
   ```

## Development

See [SongScribe_Project_Starter.md](./SongScribe_Project_Starter.md) for detailed architecture and implementation plan.

## License

MIT
