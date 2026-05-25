## Context

The backend currently includes `application.knowledge_base.urls` at `/api/knowledge_base/`. Inside that module, the router registers both `knowledge_base` and `document`, producing nested route segments. This conflicts with the documented and expected API shape.

## Decision

Use a flat REST contract:

- Knowledge bases: `/api/knowledge_base/`
- Documents: `/api/documents/`

This keeps the existing frontend knowledge-base client unchanged and matches the existing document upload spec.

## Endpoint Contract

### Knowledge Base

- `GET /api/knowledge_base/`
- `POST /api/knowledge_base/`
- `GET /api/knowledge_base/{id}/`
- `PUT /api/knowledge_base/{id}/`
- `PATCH /api/knowledge_base/{id}/`
- `DELETE /api/knowledge_base/{id}/`

### Documents

- `GET /api/documents/`
- `POST /api/documents/`
- `GET /api/documents/{id}/`
- `PUT /api/documents/{id}/`
- `PATCH /api/documents/{id}/`
- `DELETE /api/documents/{id}/`
- `POST /api/documents/upload/`
- `GET /api/documents/{id}/status/`
- `GET /api/documents/{id}/versions/`

## Implementation Notes

- Keep `KnowledgeBaseViewSet` and `DocumentViewSet` unchanged.
- Register each viewset with an empty router prefix in separate URL modules.
- Mount `application.knowledge_base.urls` at `/api/knowledge_base/`.
- Mount a new document URL module at `/api/documents/`.
