## Why

We need a structured way to upload, manage, and track documents within different knowledge bases. This forms the foundation for data ingestion, allowing files to be stored, versioned, and tracked through processing jobs before their text is chunked and vectorized for RAG applications.

## What Changes

- **Models**: Add `Document`, `DocumentVersion`, `IngestJob`, and `Chunk` to `application/knowledge_base/models.py`.
- **Migrations**: Generate and apply Django migrations for the new models.
- **CRUD Endpoints**: Implement `DocumentViewSet` with standard CRUD operations based on `CustomModelViewSet`.
- **Upload Endpoint**: Add `POST /api/documents/upload/` for file upload with format and size validation.
- **List Endpoint**: Add `GET /api/documents/` supporting knowledge base and state filtering.
- **Delete Endpoint**: Add `DELETE /api/documents/{id}/` that cascades to related `Chunk` and `IngestJob` records.
- **Status & Version Endpoints**: Add `GET /api/documents/{id}/status/` and `GET /api/documents/{id}/versions/`.

## Capabilities

### New Capabilities
- `document-models`: Core data models for document entities, versions, jobs, and chunks.
- `document-crud-api`: REST API endpoints for uploading, listing, deleting, and checking the status and versions of documents.

### Modified Capabilities

## Impact

- **Database**: 4 new tables added to PostgreSQL in the `knowledge_base` app.
- **Storage**: Files will be saved to `MEDIA_ROOT`, organized by knowledge base directories.
- **API**: New endpoints exposed under `/api/documents/`.
