# Future Development Guide

## Summary

This project starts from Django-Vue3-Admin and extends it into an enterprise knowledge-base and RAG/customer-service platform.

The product goal is:

```text
RBAC admin platform
  -> knowledge-base management
  -> document upload and async ingestion
  -> chunking and embeddings
  -> vector retrieval
  -> LLM answer generation
  -> citations, conversations, and task monitoring
```

## Current State

The base admin platform is present: authentication, users, roles, menus, permissions, system configuration, files, logs, and common CRUD infrastructure.

The RAG slice currently includes:

- Backend app: `backend/application/knowledge_base/`
- Frontend views: `web/src/views/knowledge_base/`
- Models: `KnowledgeBase`, `Document`, `DocumentVersion`, `IngestJob`, `Chunk`
- APIs: knowledge-base CRUD, document CRUD actions, upload, status, versions
- Ingestion: Celery task `process_document_async(job_id)`
- Parsing: PDF via PyMuPDF with pdfplumber fallback, DOCX via python-docx, TXT/MD readers
- Chunking: paragraph-oriented text normalization and chunk creation
- Deployment: Docker Compose with Django, PostgreSQL/pgvector, Redis, Celery, and web/Nginx

The active OpenSpec change is `async-document-processing`. Its task list is complete, but it should be validated and archived after confirming behavior.

## Important Gaps

The implementation is not yet a complete RAG system.

Missing or incomplete:

- Real document-management UI in the knowledge-base dashboard
- Task monitoring UI for `IngestJob`
- Embedding generation
- pgvector migration and vector column/index strategy
- Retrieval endpoint over chunks
- Conversation and message models
- Chat/Q&A API
- Q&A frontend with cited sources
- Tests for upload, async parsing, route contracts, retrieval, and chat

## Final Route Contract

The API route alignment change defines this canonical contract:

- Knowledge bases: `/api/knowledge_base/`
- Documents: `/api/documents/`
- Document upload: `/api/documents/upload/`
- Document status: `/api/documents/{id}/status/`
- Document versions: `/api/documents/{id}/versions/`

See `docs/api-endpoint-contract.md` for the full endpoint table. Do not use old nested routes such as `/api/knowledge_base/knowledge_base/` or `/api/knowledge_base/document/`.

## Recommended Next Sequence

1. **Document dashboard**
   Build document upload/list/delete/status/version UI under `web/src/views/knowledge_base/dashboard/`.

2. **Task visibility**
   Add a jobs table or status panel showing `pending`, `processing`, `completed`, `failed`, timestamps, and error messages.

3. **Ingestion validation**
   Add backend tests or smoke scripts for TXT/MD/PDF/DOCX upload and chunk creation.

4. **Embedding phase**
   Choose embedding provider boundary. Add embedding fields/migrations, generation task, retry/failure handling, and config storage.

   Recommended provider for China-friendly access: Alibaba Cloud Model Studio / DashScope compatible-mode embeddings.
   DeepSeek is not the default here because its public API currently does not expose a dedicated embeddings endpoint.
   Suggested local environment:

   ```env
   EMBEDDING_PROVIDER=dashscope
   EMBEDDING_DASHSCOPE_API_KEY=<your-dashscope-api-key>
   EMBEDDING_MODEL=text-embedding-v4
   EMBEDDING_DIMENSION=1024
   EMBEDDING_VECTOR_STORAGE_DIMENSION=1024
   EMBEDDING_BATCH_SIZE=10
   EMBEDDING_TIMEOUT=30
   ```
   Keep `EMBEDDING_DIMENSION` aligned with `EMBEDDING_VECTOR_STORAGE_DIMENSION`; changing the stored dimension requires a database migration.

5. **Retrieval phase**
   Add vector search endpoint over chunks, filtered by knowledge-base permissions.

6. **Chat phase**
   Add `Conversation` and `Message` models, chat endpoint, retrieval-augmented prompt construction, response persistence, and citations.

7. **Frontend Q&A**
   Build the question interface, answer display, cited source list, and conversation history.

8. **Archive completed OpenSpec changes**
   Once validation passes, archive `async-document-processing` and keep specs as the source of truth.

## Code Map

Backend:

- `backend/application/settings.py`: Django settings, installed apps, REST framework, Celery imports
- `backend/application/urls.py`: API mounting
- `backend/application/celery.py`: Celery app and worker prefetch setting
- `backend/application/knowledge_base/models.py`: RAG data model
- `backend/application/knowledge_base/views.py`: CRUD, upload, status, versions
- `backend/application/knowledge_base/tasks.py`: async parsing task
- `backend/application/knowledge_base/parsers.py`: file extraction and chunking
- `backend/dvadmin/system/fixtures/init_menu.json`: backend-driven frontend menu routes

Frontend:

- `web/src/views/knowledge_base/portal/index.vue`: knowledge-base list and CRUD UI
- `web/src/views/knowledge_base/portal/api.ts`: knowledge-base API client
- `web/src/views/knowledge_base/dashboard/index.vue`: placeholder workspace
- `web/src/router/backEnd.ts`: backend-driven route resolution
- `web/src/utils/service.ts`: request wrapper

Specs and docs:

- `openspec/specs/knowledge-base/spec.md`
- `openspec/specs/document-models/spec.md`
- `openspec/specs/document-crud-api/spec.md`
- `openspec/changes/async-document-processing/`
- `docs/项目需求规格说明书.md`
- `docs/系统设计说明书.md`

## Development Principles

- Keep OpenSpec, backend, frontend, and docs in agreement.
- Prefer one small capability per change.
- Match the existing admin framework instead of introducing a parallel architecture.
- Treat async ingestion as a durable pipeline: every failure should become visible state.
- Keep permissions in mind for every retrieval and document endpoint.
- Do not add LLM calls directly inside request/response paths; use service boundaries and background work where latency or retries matter.
