## Context

The backend is currently migrating to support RAG workflows. We need a robust document management subsystem to handle file uploads, metadata tracking, version control, and storage of extracted chunks. This feature focuses on the Django ORM models and basic endpoints required to facilitate file intake.

## Goals / Non-Goals

**Goals:**
- Design a scalable relational model for managing Documents, Job status, and text chunks.
- Expose standard REST endpoints based on Django REST Framework and existing `CustomModelViewSet` classes.
- Validate incoming file types (PDF, DOCX, Markdown, TXT) and enforce file size constraints.

**Non-Goals:**
- Implementing the Celery asynchronous worker to parse/chunk documents (out of scope for this step, though the models should support it).
- PGVector integration and actual embedding logic (Chunk `embedding` will just be a reserved field for now).

## Decisions

- **Storage Location**: Uploaded files will be stored in `MEDIA_ROOT/knowledge_base/<kb_id>/`, grouping documents logically by their associated knowledge base.
- **Model relationships**:
  - `Document` belongs to a Knowledge Base.
  - `DocumentVersion` belongs to a `Document`.
  - `IngestJob` belongs to a `Document` (or Version).
  - `Chunk` belongs to a `Document` (or Version), with metadata for tracking `chunk_index`.
- **API Base**: Use `dvadmin` base classes (`CustomModelViewSet`) to inherit RBAC/audit logging if applicable, else rely on standard DRF APIView for upload parsing.

## Risks / Trade-offs

- **Storage bloat**: Storing multiple versions of 50MB files could consume disk space quickly.
  *Mitigation*: We will track versions properly and perhaps implement cleanup later.
- **Memory during chunks parsing**: `Chunk` table might grow massively.
  *Mitigation*: Ensure chunk indexes and foreign keys are adequately indexed with Database indexes.
