## MODIFIED Requirements

### Requirement: Document Upload Endpoint
The system MUST provide a `POST /api/documents/upload/` endpoint that validates extensions and size constraints for document uploads. Document APIs MUST be rooted directly under `/api/documents/` without redundant nested prefixes such as `/api/knowledge_base/document/`. JSON responses MUST use the dvadmin envelope with `code`, `data`, and `msg`. The upload endpoint behavior MUST be covered by backend regression tests.

#### Scenario: Valid document upload
- **WHEN** backend tests upload a supported file under 50MB to a valid knowledge base using multipart fields `knowledge_base_id` and `file`
- **THEN** the tests verify the file is saved locally, the corresponding ORM objects are persisted, asynchronous parsing is queued or executed synchronously for the test, and the API returns the created document inside the dvadmin `data` field.

#### Scenario: Invalid file type
- **WHEN** backend tests upload an unsupported file extension
- **THEN** the tests verify the API returns a 400 Bad Request response using the dvadmin error envelope.

### Requirement: Document Management Endpoints
The system MUST expose generic CRUD functionality combined with state querying for existing Document entities under `/api/documents/`. Custom document actions MUST return dvadmin-standard JSON envelopes, and those envelopes MUST be covered by backend regression tests.

#### Scenario: Retrieving document processing status
- **WHEN** backend tests perform a `GET` request on `/api/documents/{id}/status/`
- **THEN** the tests verify related `IngestJob` records are returned ordered newest first inside the dvadmin `data` field.

#### Scenario: Retrieving document versions
- **WHEN** backend tests perform a `GET` request on `/api/documents/{id}/versions/`
- **THEN** the tests verify related `DocumentVersion` records are returned ordered newest first inside the dvadmin `data` field.
