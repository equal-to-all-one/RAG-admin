## Overview

Add focused Django tests around the document upload and ingestion path. The tests should exercise the real viewset actions and parser/task code while avoiding dependence on a running Celery worker by running the task eagerly or mocking the delay call to execute synchronously.

## Test Strategy

- Use Django REST Framework test utilities already available in the backend dependency set.
- Create a superuser or authenticated user in test setup.
- Create a `KnowledgeBase` row for uploads.
- Upload an in-memory `.txt` file to `/api/documents/upload/`.
- Configure Celery eager execution for the test or patch the upload task trigger so `process_document_async` runs in-process.
- Assert database side effects:
  - one `Document`
  - one `DocumentVersion`
  - one `IngestJob` with `completed`
  - at least one `Chunk`
- Assert response side effects:
  - upload returns dvadmin envelope
  - status returns jobs in `data`
  - versions returns versions in `data`

## Constraints

- Keep tests scoped to the knowledge-base app.
- Do not require the local frontend or browser automation.
- Prefer test temp media storage so uploaded files do not pollute `backend/media`.
