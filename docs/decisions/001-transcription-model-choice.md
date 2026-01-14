# ADR 001: Transcription Model Choice

## Status
Proposed

## Context
We need to select a transcription model/library for converting audio stems to note events (MIDI). This is a critical component that affects accuracy, performance, and development complexity.

## Decision Drivers
- Accuracy of transcription
- Ease of integration
- Performance (processing time)
- Resource requirements (CPU/GPU, memory)
- License compatibility
- Community support and maintenance

## Considered Options

### Option 1: BasicPitch (Spotify)
- **Pros**: 
  - Open source, well-maintained
  - Good accuracy for monophonic and polyphonic audio
  - Python library, easy to integrate
  - Pre-trained models available
- **Cons**: 
  - May require GPU for reasonable performance
  - Less accurate for complex polyphonic music

### Option 2: Onsets and Frames (Google Magenta)
- **Pros**: 
  - Strong research backing
  - Good for polyphonic transcription
- **Cons**: 
  - More complex to integrate
  - Requires TensorFlow
  - Older model, less maintained

### Option 3: Piano Transcription (MIT)
- **Pros**: 
  - Specialized for piano
  - Good accuracy for piano
- **Cons**: 
  - Limited to piano only
  - Not suitable for other instruments

### Option 4: BasicPitch with fallback to simpler onset detection
- **Pros**: 
  - Best of both worlds
  - Graceful degradation
- **Cons**: 
  - More complex implementation

## Decision
Start with **BasicPitch** for MVP because:
1. Good balance of accuracy and ease of integration
2. Active maintenance and community
3. Works reasonably well for multiple instruments
4. Can be containerized easily
5. Can add more specialized models later if needed

## Consequences
- Need to handle GPU availability (CPU fallback)
- May need to optimize for longer audio files
- Consider caching models to reduce startup time
- May need to add quantization/post-processing for better results

## Future Considerations
- Evaluate specialized models per instrument type (guitar, piano, etc.)
- Consider ensemble approaches for better accuracy
- Monitor new model releases (e.g., MusicGen, AudioLM-based approaches)
