## Overview

Expose ingestion jobs as a first-class monitoring resource under the document API namespace and surface them in the existing knowledge-base dashboard. The backend endpoint returns a paginated dvadmin response so the frontend can use the same response normalization patterns as document lists.

## Backend Design

- Add an `IngestJobViewSet` mounted at `/api/ingest_jobs/`.
- Support filters:
  - `knowledge_base`: jobs whose document belongs to a knowledge base
  - `document`: jobs for a single document
  - `status`: pending, processing, completed, failed
  - `file_name`: document file name contains value
- Return serialized job rows with enough document context for monitoring, including document ID, file name, file type, and knowledge base ID.

## Frontend Design

- Add a Jobs tab to `web/src/views/knowledge_base/dashboard/index.vue`.
- Load `/api/ingest_jobs/` filtered by current `kbId`.
- Display status tags, file name, create/start/finish times, and error message.
- Provide filters for file name and job status.
- Poll while visible jobs are pending or processing.

## Verification

- Add targeted backend tests for listing jobs by knowledge base and status.
- Run Django tests in Docker.
- Run frontend build.
