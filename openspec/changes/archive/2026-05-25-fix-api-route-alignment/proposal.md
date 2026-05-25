## Why

The current knowledge-base router is mounted at `/api/knowledge_base/` and also registers a nested `knowledge_base` prefix, which likely exposes `/api/knowledge_base/knowledge_base/`. Meanwhile, the frontend calls `/api/knowledge_base/`, and the document API spec already names `/api/documents/upload/`. This mismatch blocks reliable frontend integration and makes future document dashboard work ambiguous.

## What Changes

- Flatten the knowledge-base endpoint so `KnowledgeBaseViewSet` is rooted at `/api/knowledge_base/`.
- Expose `DocumentViewSet` under `/api/documents/`, including `/api/documents/upload/`, `/api/documents/{id}/status/`, and `/api/documents/{id}/versions/`.
- Document the final API endpoint contract in docs and OpenSpec specs.
- Preserve existing viewset behavior while changing only URL mounting.

## Impact

- Frontend knowledge-base portal calls align with backend routing.
- Future document UI can target `/api/documents/` consistently.
- Old nested endpoints such as `/api/knowledge_base/knowledge_base/` and `/api/knowledge_base/document/` are no longer the canonical contract.
