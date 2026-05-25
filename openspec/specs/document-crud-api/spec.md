## Purpose
Define API endpoints for RAG document upload and CRUD operations.

## Requirements

### Requirement: Document Upload Endpoint
The system MUST provide a `POST /api/documents/upload/` endpoint that validates extensions and size constraints for document uploads. Document APIs MUST be rooted directly under `/api/documents/` without redundant nested prefixes such as `/api/knowledge_base/document/`.

#### Scenario: Valid document upload
- **WHEN** an authenticated user uploads a PDF file under 50MB to a valid knowledge base
- **THEN** the file is saved locally to the MEDIA_ROOT folder and the corresponding ORM objects are persisted.

#### Scenario: Invalid file size
- **WHEN** an authenticated user uploads a file exceeding 50MB
- **THEN** the API returns a 400 Bad Request error specifying the size limit failure.

### Requirement: Document Management Endpoints
The system MUST expose generic CRUD functionality combined with state querying for existing Document entities under `/api/documents/`.

#### Scenario: Retrieving the document list
- **WHEN** a client performs a `GET` request on `/api/documents/`
- **THEN** it returns a paginated list of Document entities filtered by knowledge base, state, or user read permissions.

#### Scenario: Deleting a Document
- **WHEN** a client performs a `DELETE` request on `/api/documents/{id}/`
- **THEN** the `Document`, relevant `Chunk` and `IngestJob` records are permanently removed from the system.

#### Scenario: Retrieving document processing status
- **WHEN** a client performs a `GET` request on `/api/documents/{id}/status/`
- **THEN** it returns the related `IngestJob` records for that document.

#### Scenario: Retrieving document versions
- **WHEN** a client performs a `GET` request on `/api/documents/{id}/versions/`
- **THEN** it returns the related `DocumentVersion` records for that document.
