## Purpose
Define knowledge-base-level monitoring behavior for document ingestion jobs.

## Requirements

### Requirement: Knowledge Base Ingest Job List
The system SHALL expose a knowledge-base-level ingest job monitoring endpoint that returns paginated dvadmin-standard JSON responses.

#### Scenario: Listing jobs for a knowledge base
- **WHEN** an authenticated administrator requests `GET /api/ingest_jobs/?knowledge_base={id}`
- **THEN** the API returns ingest jobs whose documents belong to that knowledge base, ordered newest first, with document context included in each row.

#### Scenario: Filtering jobs by status
- **WHEN** an authenticated administrator requests `GET /api/ingest_jobs/?knowledge_base={id}&status=failed`
- **THEN** the API returns only failed jobs for that knowledge base.

#### Scenario: Filtering jobs by document file name
- **WHEN** an authenticated administrator requests `GET /api/ingest_jobs/?knowledge_base={id}&file_name=policy`
- **THEN** the API returns only jobs whose related document file name contains `policy`.

### Requirement: Dashboard Job Monitoring
The knowledge-base dashboard SHALL provide a Jobs tab that monitors ingestion jobs across the selected knowledge base.

#### Scenario: Viewing job history
- **WHEN** an administrator opens the Jobs tab for a selected knowledge base
- **THEN** the dashboard lists ingest jobs with document name, status, created time, start time, finish time, and error message.

#### Scenario: Monitoring active jobs
- **WHEN** visible jobs are pending or processing
- **THEN** the dashboard automatically refreshes the Jobs tab until visible jobs become terminal.

#### Scenario: Inspecting failures
- **WHEN** a visible ingest job has failed with an error message
- **THEN** the Jobs tab displays the failed state and error message without requiring the administrator to open each document status drawer.
