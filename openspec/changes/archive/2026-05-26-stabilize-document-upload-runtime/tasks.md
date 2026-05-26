## 1. Runtime Stabilization

- [x] 1.1 Configure Celery broker and result backend to use Docker Redis.
- [x] 1.2 Lazy-import PyMuPDF inside PDF extraction and preserve pdfplumber fallback.
- [x] 1.3 Fix document processing path resolution to avoid `media/media/...` paths.
- [x] 1.4 Return dvadmin JSON envelopes from upload/status/version document actions.

## 2. Contract and Verification

- [x] 2.1 Document multipart upload fields and response envelope in the endpoint contract.
- [x] 2.2 Rebuild/restart Docker backend services after parser dependency changes.
- [x] 2.3 Run Django system checks inside Docker.
- [x] 2.4 Smoke-test upload from local Vite frontend to Docker backend and confirm Celery chunk creation.
