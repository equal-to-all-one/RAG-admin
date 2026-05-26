## Why

The document upload flow reached the UI but failed under the Docker backend runtime because parser imports, Celery broker defaults, file path resolution, and response envelopes were not aligned with the actual deployment shape. This change records the stabilization needed for uploads to complete reliably from local Vite frontend to Docker Django/Celery backend.

## What Changes

- Configure Celery to use the Docker Redis broker/result backend instead of falling back to RabbitMQ.
- Keep PDF parsing resilient when PyMuPDF cannot load its native library by importing it lazily and falling back to `pdfplumber`.
- Resolve stored document file paths without double-prefixing `MEDIA_ROOT`.
- Return dvadmin-standard JSON envelopes for document upload/status/version actions.
- Document the final upload contract, including multipart fields and response shape.

## Capabilities

### New Capabilities

### Modified Capabilities
- `async-doc-processing`: Runtime processing must work inside the Docker Celery backend with Redis and resilient parser imports.
- `document-crud-api`: Document upload/status/version actions must use the dvadmin response envelope expected by the frontend.

## Impact

- **Backend**: `knowledge_base` parser/task/view runtime behavior and global Celery settings.
- **Frontend integration**: Existing dashboard request service can consume upload/status/version responses without non-standard response errors.
- **Documentation**: Endpoint contract now records the dvadmin envelope and multipart upload requirements.
