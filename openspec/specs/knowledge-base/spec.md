# knowledge-base Specification

## Purpose
TBD - created by archiving change add-knowledge-base-model. Update Purpose after archive.
## Requirements
### Requirement: Knowledge Base Model Configuration
The system SHALL provide a `KnowledgeBase` Django model extending the project's base properties (such as `CoreModel` or equivalent tenant isolation patterns). The model MUST include attributes: `name`, `description`, `visibility`, and `status`.

#### Scenario: Model Schema Fields
- **WHEN** the `KnowledgeBase` model is initialized and migrations are generated
- **THEN** it contains `name` (CharField), `description` (TextField), `visibility` (IntegerField), and `status` (IntegerField), and inherits standard audit fields.

### Requirement: Knowledge Base APIs
The system SHALL expose RESTful API endpoints for the `KnowledgeBase` model using Django Rest Framework and the generic viewsets defined by `dvadmin`, rooted directly under the path `/api/knowledge_base/` without redundant nested prefixes such as `/api/knowledge_base/knowledge_base/`.

#### Scenario: CRUD Operations
- **WHEN** an authenticated user calls the Knowledge Base endpoints (for example `GET /api/knowledge_base/` or `GET /api/knowledge_base/{id}/`)
- **THEN** they can Create, Read, Update, and Delete knowledge base entities according to their RBAC permissions.

### Requirement: Knowledge Base Deletion Cleanup
The system MUST remove uploaded document files and the per-knowledge-base media directory when deleting a knowledge base. Database descendants, including documents, document versions, ingest jobs, chunks, conversations, and messages, MUST continue to be removed through the existing knowledge-base deletion flow.

#### Scenario: Delete knowledge base with uploaded documents
- **WHEN** an authenticated user deletes a knowledge base that has uploaded documents and document versions
- **THEN** the knowledge base and descendant database records are deleted, the uploaded document files for that knowledge base are removed from storage, and the knowledge-base media directory is removed.

#### Scenario: Delete knowledge base with duplicate file references
- **WHEN** a document and its initial document version reference the same uploaded file path
- **THEN** the deletion cleanup removes the file once without failing because of the duplicate reference.

