## Why

Deleting a knowledge base currently removes database descendants through model relationships, but it does not run the document delete cleanup path that removes uploaded files. This can leave orphaned media files under `MEDIA_ROOT/knowledge_base/<id>/`, wasting storage and making deleted knowledge bases recoverable from disk.

## What Changes

- Add explicit knowledge-base deletion cleanup behavior for uploaded document files and the knowledge-base media directory.
- Preserve existing API shape: `DELETE /api/knowledge_base/{id}/` remains the knowledge-base delete endpoint.
- Keep cleanup server-side so frontend and API clients receive consistent behavior.
- Add backend regression coverage for deleting a knowledge base with uploaded document/version files.

## Capabilities

### New Capabilities

### Modified Capabilities
- `knowledge-base`: knowledge-base deletion must remove associated uploaded document files and media directories in addition to database records.

## Impact

- Backend `KnowledgeBaseViewSet.destroy()` in `backend/application/knowledge_base/views.py`.
- Backend knowledge-base tests in `backend/application/knowledge_base/tests.py`.
- No API route or frontend contract changes.
