# API Endpoint Contract

This document records the canonical API routes for the RAG knowledge-base module.

## Knowledge Base

`KnowledgeBaseViewSet` is mounted directly at `/api/knowledge_base/`.

| Method | Path | Purpose |
|---|---|---|
| GET | `/api/knowledge_base/` | List knowledge bases |
| POST | `/api/knowledge_base/` | Create a knowledge base |
| GET | `/api/knowledge_base/{id}/` | Retrieve a knowledge base |
| PUT | `/api/knowledge_base/{id}/` | Replace a knowledge base |
| PATCH | `/api/knowledge_base/{id}/` | Partially update a knowledge base |
| DELETE | `/api/knowledge_base/{id}/` | Delete a knowledge base |

## Documents

`DocumentViewSet` is mounted directly at `/api/documents/`.

| Method | Path | Purpose |
|---|---|---|
| GET | `/api/documents/` | List documents |
| POST | `/api/documents/` | Create a document record through generic CRUD |
| GET | `/api/documents/{id}/` | Retrieve a document |
| PUT | `/api/documents/{id}/` | Replace a document |
| PATCH | `/api/documents/{id}/` | Partially update a document |
| DELETE | `/api/documents/{id}/` | Delete a document and related records |
| POST | `/api/documents/upload/` | Upload a file and create document/version/job records |
| GET | `/api/documents/{id}/status/` | Retrieve ingest jobs for a document |
| GET | `/api/documents/{id}/versions/` | Retrieve document versions |

## Non-Canonical Routes

These old nested shapes are not the final contract and should not be used by frontend code:

- `/api/knowledge_base/knowledge_base/`
- `/api/knowledge_base/document/`
- `/api/knowledge_base/document/upload/`

Future frontend work should use `/api/knowledge_base/` for knowledge bases and `/api/documents/` for documents.
