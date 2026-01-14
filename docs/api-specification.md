# SongScribe API Specification

## Base URL
```
http://localhost:8000/api/v1
```

## Authentication
All endpoints (except auth endpoints) require authentication via JWT token in the Authorization header:
```
Authorization: Bearer <token>
```

## Endpoints

### Authentication

#### POST /auth/login
Handle authentication (delegated to Clerk/Auth.js)

#### POST /auth/logout
Handle logout (delegated to Clerk/Auth.js)

---

### Projects

#### POST /projects
Create a new project

**Request Body:**
```json
{
  "title": "My Song Project"
}
```

**Response:**
```json
{
  "id": "uuid",
  "user_id": "uuid",
  "title": "My Song Project",
  "created_at": "2024-01-01T00:00:00Z",
  "updated_at": "2024-01-01T00:00:00Z"
}
```

#### GET /projects
List all projects for the authenticated user

**Query Parameters:**
- `limit` (optional): Number of results (default: 20)
- `offset` (optional): Pagination offset (default: 0)

**Response:**
```json
{
  "items": [
    {
      "id": "uuid",
      "title": "My Song Project",
      "created_at": "2024-01-01T00:00:00Z"
    }
  ],
  "total": 10,
  "limit": 20,
  "offset": 0
}
```

#### GET /projects/{project_id}
Get project details including tracks, assets, and jobs

**Response:**
```json
{
  "id": "uuid",
  "title": "My Song Project",
  "created_at": "2024-01-01T00:00:00Z",
  "tracks": [
    {
      "id": "uuid",
      "name": "guitar",
      "confidence": 0.95,
      "stem_asset_id": "uuid"
    }
  ],
  "assets": [
    {
      "id": "uuid",
      "type": "input",
      "kind": "audio",
      "url": "https://...",
      "meta": {}
    }
  ],
  "jobs": [
    {
      "id": "uuid",
      "status": "done",
      "progress": 100,
      "created_at": "2024-01-01T00:00:00Z"
    }
  ]
}
```

#### DELETE /projects/{project_id}
Delete a project and all associated data

**Response:** 204 No Content

---

### Upload / URL Ingest

#### POST /projects/{project_id}/upload
Get presigned URL for direct upload to object storage

**Request Body:**
```json
{
  "filename": "song.mp3",
  "content_type": "audio/mpeg"
}
```

**Response:**
```json
{
  "upload_url": "https://s3...",
  "asset_id": "uuid",
  "expires_in": 3600
}
```

#### POST /projects/{project_id}/ingest-url
Ingest audio from a video URL (YouTube, etc.)

**Request Body:**
```json
{
  "url": "https://www.youtube.com/watch?v=..."
}
```

**Response:**
```json
{
  "job_id": "uuid",
  "status": "queued"
}
```

---

### Jobs

#### POST /projects/{project_id}/transcribe
Enqueue full transcription pipeline

**Request Body:**
```json
{
  "input_asset_id": "uuid"
}
```

**Response:**
```json
{
  "job_id": "uuid",
  "status": "queued"
}
```

#### GET /jobs/{job_id}
Get job status and progress

**Response:**
```json
{
  "id": "uuid",
  "project_id": "uuid",
  "status": "running",
  "progress": 45,
  "error": null,
  "created_at": "2024-01-01T00:00:00Z",
  "updated_at": "2024-01-01T00:05:00Z"
}
```

#### GET /jobs/{job_id}/events
Server-Sent Events stream for real-time progress updates

**Response:** SSE stream with events:
```
event: progress
data: {"progress": 50}

event: status
data: {"status": "running"}

event: done
data: {"output_assets": [...]}
```

---

### Tracks

#### GET /projects/{project_id}/tracks
List all tracks for a project

**Response:**
```json
{
  "items": [
    {
      "id": "uuid",
      "name": "guitar",
      "confidence": 0.95,
      "stem_asset_id": "uuid",
      "transcription": {
        "id": "uuid",
        "midi_asset_id": "uuid",
        "musicxml_asset_id": "uuid"
      }
    }
  ]
}
```

#### GET /tracks/{track_id}
Get track details including transcription

**Response:**
```json
{
  "id": "uuid",
  "project_id": "uuid",
  "name": "guitar",
  "confidence": 0.95,
  "stem_asset_id": "uuid",
  "transcription": {
    "id": "uuid",
    "midi_asset_id": "uuid",
    "musicxml_asset_id": "uuid",
    "meta": {
      "tempo": 120,
      "key": "C major"
    }
  }
}
```

---

### Assets

#### GET /assets/{asset_id}/download
Get download URL for an asset

**Response:**
```json
{
  "download_url": "https://s3...",
  "expires_in": 3600
}
```

---

## Error Responses

All errors follow this format:

```json
{
  "error": {
    "code": "ERROR_CODE",
    "message": "Human-readable error message",
    "details": {}
  }
}
```

### Common Error Codes

- `UNAUTHORIZED` (401): Missing or invalid authentication
- `FORBIDDEN` (403): User doesn't have access to resource
- `NOT_FOUND` (404): Resource doesn't exist
- `VALIDATION_ERROR` (422): Invalid request data
- `INTERNAL_ERROR` (500): Server error
