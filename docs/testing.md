# Testing Guide

## Overview
This document outlines the testing strategy for SongScribe.

## Test Types

### Unit Tests
- **Location**: `apps/api/tests/`, `apps/web/__tests__/`
- **Framework**: pytest (backend), Jest (frontend)
- **Coverage Target**: >70%

### Integration Tests
- **Location**: `apps/api/tests/integration/`
- **Framework**: pytest with test database
- **Scope**: API endpoints, database operations

### E2E Tests
- **Location**: `tests/e2e/`
- **Framework**: Playwright (recommended)
- **Scope**: Critical user flows

## Running Tests

### Backend Tests
```bash
cd apps/api
pytest
```

### Frontend Tests
```bash
cd apps/web
pnpm test
```

### E2E Tests
```bash
pnpm test:e2e
```

## Test Coverage

### Current Coverage
- Backend: Basic CRUD operations
- Frontend: Component rendering
- E2E: Not yet implemented

### Target Coverage Areas
- [x] Project CRUD operations
- [x] Basic UI components
- [ ] Job processing
- [ ] File upload
- [ ] Audio processing
- [ ] Transcription pipeline
- [ ] Error handling
- [ ] Authentication

## Test Data

### Fixtures
- Test users
- Sample audio files
- Mock S3 responses

### Database
- Use test database for integration tests
- Reset between tests
- Use transactions for isolation

## CI/CD Integration

Tests run automatically on:
- Pull requests
- Pushes to main branch

See `.github/workflows/ci.yml` for configuration.

## Best Practices

1. **Isolation**: Each test should be independent
2. **Cleanup**: Clean up test data after tests
3. **Mocking**: Mock external services (S3, Redis)
4. **Fixtures**: Use fixtures for common setup
5. **Naming**: Use descriptive test names

## Future Improvements

- Add E2E test suite
- Increase coverage to >80%
- Add performance tests
- Add security tests
- Add load tests
