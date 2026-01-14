# ADR 003: Job Queue System Choice

## Status
Accepted

## Context
We need an asynchronous job queue system to handle compute-intensive tasks (audio processing, separation, transcription) without blocking the API.

## Decision Drivers
- Ease of integration with Python/FastAPI
- Reliability and error handling
- Progress tracking
- Scalability
- Development simplicity

## Considered Options

### Option 1: Celery with Redis
- **Pros**: 
  - Mature, battle-tested
  - Rich feature set (retries, scheduling, monitoring)
  - Good Python integration
  - Active community
- **Cons**: 
  - More complex setup
  - Requires separate broker and result backend

### Option 2: RQ (Redis Queue)
- **Pros**: 
  - Simpler than Celery
  - Good for smaller projects
  - Easy to understand
- **Cons**: 
  - Less feature-rich
  - Smaller community
  - Limited scalability

### Option 3: Arq
- **Pros**: 
  - Modern, async-first
  - Good performance
- **Cons**: 
  - Smaller ecosystem
  - Less documentation/examples

### Option 4: Background Tasks (FastAPI built-in)
- **Pros**: 
  - No external dependencies
  - Simple
- **Cons**: 
  - No persistence
  - No retry mechanism
  - Not suitable for long-running jobs

## Decision
Use **Celery with Redis** because:
1. Most mature and feature-rich option
2. Excellent for long-running, compute-intensive tasks
3. Built-in retry and error handling
4. Good monitoring tools (Flower)
5. Scales well as project grows

## Consequences
- Need Redis as broker and result backend
- Slightly more complex initial setup
- Can add Flower for monitoring later
- Good foundation for future scaling

## Implementation Notes
- Use Redis as both broker and result backend
- Configure task routing for different job types
- Implement progress tracking via task state
- Set appropriate task timeouts
- Consider task priorities for different job types
