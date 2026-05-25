## ADDED Requirements

### Requirement: Flat Knowledge Base Endpoint Contract
The system SHALL expose knowledge-base CRUD endpoints directly under `/api/knowledge_base/` without an additional nested `knowledge_base` segment.

#### Scenario: Listing knowledge bases
- **WHEN** an authenticated client sends `GET /api/knowledge_base/`
- **THEN** the request is routed to `KnowledgeBaseViewSet` list behavior.

#### Scenario: Managing a knowledge base
- **WHEN** an authenticated client sends requests to `/api/knowledge_base/{id}/`
- **THEN** the request is routed to `KnowledgeBaseViewSet` detail behavior.

### Requirement: Flat Document Endpoint Contract
The system SHALL expose document CRUD and document actions directly under `/api/documents/`.

#### Scenario: Uploading a document
- **WHEN** an authenticated client sends `POST /api/documents/upload/`
- **THEN** the request is routed to `DocumentViewSet.upload`.

#### Scenario: Querying document processing status
- **WHEN** an authenticated client sends `GET /api/documents/{id}/status/`
- **THEN** the request is routed to `DocumentViewSet.status`.

#### Scenario: Querying document versions
- **WHEN** an authenticated client sends `GET /api/documents/{id}/versions/`
- **THEN** the request is routed to `DocumentViewSet.versions`.
