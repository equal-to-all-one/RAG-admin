## 1. Backend Monitoring API

- [x] 1.1 Add serializer fields that expose related document context for ingest jobs.
- [x] 1.2 Add `/api/ingest_jobs/` list endpoint with knowledge base, document, status, and file name filters.
- [x] 1.3 Add backend tests for knowledge-base and status filtering.

## 2. Frontend Monitoring UI

- [x] 2.1 Add dashboard API wrapper for ingest job list.
- [x] 2.2 Add Jobs tab with filters, table, refresh, status tags, and error visibility.
- [x] 2.3 Poll active jobs while the Jobs tab is visible.

## 3. Verification and Archive

- [x] 3.1 Run targeted Django tests in Docker.
- [x] 3.2 Run frontend build.
- [x] 3.3 Sync specs, archive the OpenSpec change, and commit.
