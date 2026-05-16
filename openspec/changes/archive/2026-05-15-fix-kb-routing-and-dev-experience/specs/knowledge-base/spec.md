## MODIFIED Requirements

### Requirement: Knowledge Base APIs
The system SHALL expose RESTful API endpoints for the `KnowledgeBase` model using Django Rest Framework and the generic viewsets defined by `dvadmin`, rooted under the path `api/knowledge_base/` instead of nested under a redundant `api/knowledge/` prefix.

#### Scenario: CRUD Operations
- **WHEN** an authenticated user calls the Knowledge Base endpoints (e.g. `/api/knowledge_base/...`)
- **THEN** they can Create, Read, Update, and Delete knowledge base entities according to their RBAC permissions.