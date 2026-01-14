# ADR 002: Source Separation Library Choice

## Status
Accepted

## Context
We need to separate audio into instrument stems (vocals, drums, bass, other) before transcription. This is a critical preprocessing step.

## Decision Drivers
- Separation quality
- Supported stem types
- Performance
- Ease of integration
- Resource requirements

## Considered Options

### Option 1: Demucs (Meta)
- **Pros**: 
  - State-of-the-art quality
  - Separates into: vocals, drums, bass, other
  - Open source, well-maintained
  - Python library
  - Multiple model variants (including lighter ones)
- **Cons**: 
  - Requires significant compute (GPU recommended)
  - Processing time scales with audio length

### Option 2: Spleeter (Deezer)
- **Pros**: 
  - Simpler, faster
  - Good baseline
- **Cons**: 
  - Lower quality than Demucs
  - Less maintained
  - Limited stem options

### Option 3: LALAL.AI API
- **Pros**: 
  - No local compute needed
  - High quality
- **Cons**: 
  - Cost per request
  - External dependency
  - Not suitable for MVP budget

## Decision
Use **Demucs** (specifically the `htdemucs` variant) because:
1. Best quality-to-effort ratio
2. Active maintenance
3. Can run on CPU (slower) or GPU (faster)
4. Separates into useful stems for transcription
5. Can optimize later with model caching and batching

## Consequences
- Worker containers need sufficient memory (4GB+ recommended)
- Processing time: ~1-2x real-time on CPU, faster on GPU
- Need to handle long audio files (chunking or streaming)
- Consider model caching to reduce startup overhead

## Implementation Notes
- Use `htdemucs` model variant (good balance of quality/speed)
- Cache model in container or volume
- Implement progress tracking for long separations
- Add timeout handling for very long audio files
