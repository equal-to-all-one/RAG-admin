# API Endpoint Contract

This document records the canonical API routes for the RAG knowledge-base module.

All JSON responses use the dvadmin envelope:

```json
{
  "code": 2000,
  "data": {},
  "msg": "success"
}
```

List endpoints also include `page`, `limit`, and `total`. Error responses use the same envelope with a non-`2000` `code`.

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

`POST /api/documents/upload/` accepts multipart form data with:

| Field | Required | Notes |
|---|---|---|
| `knowledge_base_id` | Yes | Existing knowledge-base ID |
| `file` | Yes | `.pdf`, `.docx`, `.md`, or `.txt`, max 50 MB |

The upload action returns the created document in `data` and queues asynchronous parsing. Status and version actions return arrays in `data`, ordered newest first.

## Ingest Jobs

`IngestJobViewSet` is mounted directly at `/api/ingest_jobs/`.

| Method | Path | Purpose |
|---|---|---|
| GET | `/api/ingest_jobs/` | List ingest jobs across documents |

Supported query filters:

| Field | Notes |
|---|---|
| `knowledge_base` | Return jobs whose documents belong to this knowledge-base ID |
| `document` | Return jobs for one document ID |
| `status` | Return jobs matching `pending`, `processing`, `completed`, or `failed` |
| `file_name` | Return jobs whose related document file name contains this value |

Rows include document context fields such as `document_file_name`, `document_file_type`, and `knowledge_base` in addition to the base ingest job fields.

## Embeddings

Embeddings are generated asynchronously after document parsing creates `Chunk` rows.

Recommended China-friendly provider configuration:

| Variable | Purpose |
|---|---|
| `EMBEDDING_PROVIDER=dashscope` | Use Alibaba Cloud Model Studio / DashScope compatible-mode embeddings |
| `EMBEDDING_DASHSCOPE_API_KEY` | DashScope API key |
| `EMBEDDING_MODEL=text-embedding-v4` | Initial recommended embedding model |
| `EMBEDDING_DIMENSION=1024` | Vector dimension used by the current pgvector column |
| `EMBEDDING_VECTOR_STORAGE_DIMENSION=1024` | Fixed database vector column dimension; changing this requires a migration |
| `EMBEDDING_BATCH_SIZE=10` | Chunk batch size per embedding request |
| `EMBEDDING_TIMEOUT=30` | Provider request timeout in seconds |

Local tests use `EMBEDDING_PROVIDER=fake`, which produces deterministic fixed-dimension vectors without network access.

## Non-Canonical Routes

These old nested shapes are not the final contract and should not be used by frontend code:

- `/api/knowledge_base/knowledge_base/`
- `/api/knowledge_base/document/`
- `/api/knowledge_base/document/upload/`

Future frontend work should use `/api/knowledge_base/` for knowledge bases and `/api/documents/` for documents.
