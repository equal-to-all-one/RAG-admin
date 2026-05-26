## MODIFIED Requirements

### Requirement: Knowledge Base Document Dashboard
The system SHALL provide a document management interface inside the knowledge-base dashboard for a selected knowledge base. The dashboard SHALL automatically refresh active document ingest status while visible jobs are pending or processing.

#### Scenario: Uploading a document
- **WHEN** the administrator uploads a `.pdf`, `.docx`, `.md`, or `.txt` file under 50MB
- **THEN** the frontend sends `POST /api/documents/upload/` with the file and `knowledge_base_id`, refreshes the document list, and monitors active ingest status until the latest visible jobs become terminal.

#### Scenario: Inspecting processing status
- **WHEN** the administrator opens status for a document
- **THEN** the frontend fetches `/api/documents/{id}/status/`, displays related ingest jobs, and keeps the drawer refreshed while the document's latest job is pending or processing.

#### Scenario: Displaying failed processing
- **WHEN** the latest ingest job for a visible document fails with an error message
- **THEN** the dashboard displays the failed state and exposes the error message in the table and status drawer.
