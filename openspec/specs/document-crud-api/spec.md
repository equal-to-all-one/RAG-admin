## Purpose
Define API endpoints for RAG document upload and CRUD operations.

## Requirements

### Requirement: Document Upload Endpoint
The system MUST provide a `POST /api/documents/upload/` endpoint that validates extensions and size constraints for document uploads. Document APIs MUST be rooted directly under `/api/documents/` without redundant nested prefixes such as `/api/knowledge_base/document/`. JSON responses MUST use the dvadmin envelope with `code`, `data`, and `msg`. The upload endpoint behavior MUST be covered by backend regression tests.

#### Scenario: Valid document upload
- **WHEN** an authenticated user or backend test uploads a supported file under 50MB to a valid knowledge base using multipart fields `knowledge_base_id` and `file`
- **THEN** the file is saved locally to the MEDIA_ROOT folder, the corresponding ORM objects are persisted, asynchronous parsing is queued or executed synchronously for the test, and the API returns the created document inside the dvadmin `data` field.

#### Scenario: Invalid file type
- **WHEN** an authenticated user or backend test uploads an unsupported file extension
- **THEN** the API returns a 400 Bad Request response using the dvadmin error envelope.

#### Scenario: Invalid file size
- **WHEN** an authenticated user uploads a file exceeding 50MB
- **THEN** the API returns a 400 Bad Request response using the dvadmin error envelope and specifying the size limit failure.

### Requirement: Document Management Endpoints
The system MUST expose generic CRUD functionality combined with state querying for existing Document entities under `/api/documents/`. Custom document actions MUST return dvadmin-standard JSON envelopes, and those envelopes MUST be covered by backend regression tests.

#### Scenario: Retrieving the document list
- **WHEN** a client performs a `GET` request on `/api/documents/`
- **THEN** it returns a paginated list of Document entities filtered by knowledge base, state, or user read permissions.

#### Scenario: Deleting a Document
- **WHEN** a client performs a `DELETE` request on `/api/documents/{id}/`
- **THEN** the `Document`, relevant `Chunk` and `IngestJob` records are permanently removed from the system.

#### Scenario: Retrieving document processing status
- **WHEN** a client or backend test performs a `GET` request on `/api/documents/{id}/status/`
- **THEN** it returns the related `IngestJob` records ordered newest first inside the dvadmin `data` field.

#### Scenario: Retrieving document versions
- **WHEN** a client or backend test performs a `GET` request on `/api/documents/{id}/versions/`
- **THEN** it returns the related `DocumentVersion` records ordered newest first inside the dvadmin `data` field.
