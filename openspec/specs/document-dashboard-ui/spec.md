## Purpose
Define frontend dashboard behavior for managing documents inside a selected knowledge base.

## Requirements

### Requirement: Knowledge Base Document Dashboard
The system SHALL provide a document management interface inside the knowledge-base dashboard for a selected knowledge base. The dashboard SHALL automatically refresh active document ingest status while visible jobs are pending or processing. The dashboard SHALL include a Jobs tab for knowledge-base-level ingestion monitoring.

#### Scenario: Listing dashboard documents
- **WHEN** a knowledge-base administrator opens the dashboard with a knowledge-base ID
- **THEN** the Documents tab lists documents from `/api/documents/` filtered by that knowledge base.

#### Scenario: Uploading a document
- **WHEN** the administrator uploads a `.pdf`, `.docx`, `.md`, or `.txt` file under 50MB
- **THEN** the frontend sends `POST /api/documents/upload/` with the file and `knowledge_base_id`, refreshes the document list, and monitors active ingest status until the latest visible jobs become terminal.

#### Scenario: Rejecting unsupported uploads
- **WHEN** the administrator selects an unsupported extension or a file over 50MB
- **THEN** the frontend rejects the upload before sending it to the backend.

#### Scenario: Deleting a document
- **WHEN** the administrator confirms deletion for a document row
- **THEN** the frontend sends `DELETE /api/documents/{id}/` and refreshes the list after success.

#### Scenario: Inspecting processing status
- **WHEN** the administrator opens status for a document
- **THEN** the frontend fetches `/api/documents/{id}/status/`, displays related ingest jobs, and keeps the drawer refreshed while the document's latest job is pending or processing.

#### Scenario: Displaying failed processing
- **WHEN** the latest ingest job for a visible document or a visible job monitoring row fails with an error message
- **THEN** the dashboard displays the failed state and exposes the error message in the table, status drawer, or Jobs tab as appropriate.

#### Scenario: Inspecting versions
- **WHEN** the administrator opens versions for a document
- **THEN** the frontend fetches `/api/documents/{id}/versions/` and displays related document versions.

### Requirement: Knowledge Base Dashboard Tabs
The dashboard SHALL provide tabs for document management, ingest job monitoring, Q&A chat, and settings.

#### Scenario: Opening Q&A tab
- **WHEN** a user opens the Q&A tab from a knowledge-base dashboard
- **THEN** the dashboard shows a functional chat interface tied to the current knowledge base instead of a placeholder panel.
