# Worker Pipeline Design

## Overview
The worker pipeline processes audio files through multiple stages: normalization, source separation, transcription, and export.

## Pipeline Stages

### Stage 1: Audio Normalization
**Task:** `normalize_audio`
**Input:** Raw audio file (various formats)
**Output:** Normalized WAV file (44.1kHz, mono/stereo)

**Process:**
1. Download input file from object storage
2. Use ffmpeg to:
   - Convert to WAV format
   - Normalize sample rate to 44.1kHz
   - Normalize channels (mono or stereo)
   - Normalize volume levels
3. Upload normalized file to object storage
4. Update job progress (0-20%)

**Error Handling:**
- Retry on download failures (3 attempts)
- Validate audio format before processing
- Handle corrupted files gracefully

---

### Stage 2: Source Separation
**Task:** `separate_stems`
**Input:** Normalized WAV file
**Output:** Multiple stem files (vocals, drums, bass, other)

**Process:**
1. Download normalized audio
2. Load Demucs model (cache if available)
3. Run separation:
   - Process audio through model
   - Extract stems: vocals, drums, bass, other
4. Upload each stem to object storage
5. Create track records in database
6. Update job progress (20-60%)

**Performance Considerations:**
- Model caching to reduce startup time
- Batch processing for multiple projects (future)
- GPU acceleration if available
- Progress updates during separation

**Error Handling:**
- Retry on model loading failures
- Handle out-of-memory errors
- Timeout for very long audio files

---

### Stage 3: Transcription
**Task:** `transcribe_stem`
**Input:** Stem audio file
**Output:** Note events (MIDI data structure)

**Process:**
1. Download stem audio
2. Load transcription model (BasicPitch)
3. Run transcription:
   - Convert audio to note events
   - Apply quantization (optional)
   - Estimate tempo and key
4. Store note events in memory
5. Update job progress (60-90%)

**Per-Stem Processing:**
- Process each stem in parallel (if resources allow)
- Track progress per stem
- Aggregate results

**Error Handling:**
- Retry on model failures
- Fallback to simpler onset detection if model fails
- Validate note events before export

---

### Stage 4: Export
**Task:** `export_transcription`
**Input:** Note events + metadata
**Output:** MIDI and MusicXML files

**Process:**
1. Convert note events to MIDI:
   - Use pretty_midi or mido
   - Assign instruments per track
   - Set tempo and time signature
2. Convert note events to MusicXML:
   - Use music21 or custom mapper
   - Format notation properly
   - Include metadata (tempo, key, etc.)
3. Upload MIDI and MusicXML to object storage
4. Create transcription records in database
5. Link assets to tracks
6. Update job progress (90-100%)

**Error Handling:**
- Validate MIDI/MusicXML before upload
- Retry on upload failures
- Ensure proper file format

---

## Main Pipeline Task

**Task:** `transcribe_project`
**Orchestrates all stages**

**State Machine:**
```
queued → running → 
  [normalize_audio] → 
  [separate_stems] → 
  [transcribe_stem (per stem)] → 
  [export_transcription (per stem)] → 
done
```

**Error States:**
- `failed`: Any stage fails after retries
- `partial`: Some stems failed, others succeeded

**Progress Tracking:**
- Overall progress: 0-100%
- Per-stage progress: Tracked in job metadata
- Per-stem progress: Tracked in track records

---

## Task Configuration

### Retry Policy
- Max retries: 3
- Backoff: Exponential (1s, 2s, 4s)
- Retry on: Network errors, transient failures
- Don't retry on: Validation errors, corrupted files

### Timeouts
- Normalization: 5 minutes
- Separation: 30 minutes (depends on audio length)
- Transcription: 10 minutes per stem
- Export: 2 minutes per stem
- Total pipeline: 2 hours

### Resource Limits
- Memory: 8GB per worker (adjustable)
- CPU: 4 cores recommended
- GPU: Optional but recommended for separation/transcription

---

## Monitoring

### Metrics to Track
- Job success rate
- Average processing time per stage
- Resource usage (CPU, memory, GPU)
- Error rates by stage
- Queue depth

### Logging
- Structured logging for each stage
- Progress updates
- Error details with context
- Performance metrics

---

## Future Enhancements
- Parallel processing of stems
- Streaming for very long audio files
- Incremental progress updates via WebSocket
- Job prioritization
- Batch processing for multiple projects
