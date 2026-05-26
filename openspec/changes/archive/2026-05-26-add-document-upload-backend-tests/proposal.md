## Why

The document upload path now works in Docker, but it is protected only by manual smoke testing. Backend regression tests should lock down the upload contract, async job creation, parser behavior, and response envelope before the ingestion workflow grows.

## What Changes

- Add Django backend tests for successful `.txt` upload through `/api/documents/upload/`.
- Assert upload creates `Document`, `DocumentVersion`, `IngestJob`, and parsed `Chunk` records.
- Assert status and versions endpoints return dvadmin-standard response envelopes.
- Add validation tests for unsupported file types or missing upload data where practical.

## Capabilities

### New Capabilities

### Modified Capabilities
- `document-crud-api`: The document API contract must be covered by backend regression tests.
- `async-doc-processing`: The async document parsing behavior must be testable synchronously without a live Celery worker.

## Impact

- **Backend tests**: New tests under `backend/application/knowledge_base/`.
- **Test execution**: Tests should run through Django’s test runner in the Docker backend.
- **Reliability**: Future endpoint, parser, or Celery changes will fail fast if they break upload ingestion.
