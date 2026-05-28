## Context

`DocumentViewSet.destroy()` already removes uploaded files for direct document deletion. Knowledge-base deletion uses the generic viewset delete path, so Django cascades database rows but never invokes the document viewset cleanup. Uploaded files are stored under `MEDIA_ROOT/knowledge_base/<knowledge_base_id>/`, and document/version rows can point to the same file path.

## Goals / Non-Goals

**Goals:**
- Delete physical document files when deleting a knowledge base.
- Remove the knowledge-base media directory after database deletion, including older orphaned files already inside that KB-owned directory.
- Keep database cascade behavior for documents, versions, chunks, jobs, conversations, and messages.
- Cover the behavior with a targeted backend test.

**Non-Goals:**
- Add new frontend behavior or route changes.
- Add asynchronous deletion or external object-storage cleanup.
- Change document upload storage layout.

## Decisions

- Override `KnowledgeBaseViewSet.destroy()` and collect document/version file paths before deleting the knowledge base.
  - Rationale: once database cascade runs, file paths are no longer queryable through normal relationships.
  - Alternative considered: rely on model signals. Signals would make cleanup less visible and can be harder to reason about in tests.
- Deduplicate file paths before removal.
  - Rationale: the current initial `DocumentVersion` stores the same `file_path` as `Document`, so deleting twice would create noisy errors.
- Resolve cleanup only inside `MEDIA_ROOT`.
  - Rationale: deletion must not remove arbitrary absolute paths if bad data is present.
- Remove the verified knowledge-base upload directory after file cleanup.
  - Rationale: the directory belongs only to the deleted KB and may contain orphaned files created by the previous deletion behavior.

## Risks / Trade-offs

- File deletion can fail because of OS permissions or locked files -> ignore missing files and keep API deletion behavior focused on deleting the knowledge-base record.
- Database deletion succeeds but filesystem cleanup partially fails -> use conservative cleanup and avoid deleting outside `MEDIA_ROOT`; this can leave a file behind but avoids destructive mistakes.
- Active Celery ingest jobs may still reference files -> current cascade removes job records; a future cancellation policy can improve worker coordination.
