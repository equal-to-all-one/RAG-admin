## MODIFIED Requirements

### Requirement: Knowledge Base Document Dashboard
The system SHALL provide a document management interface inside the knowledge-base dashboard for a selected knowledge base. The dashboard SHALL automatically refresh active document ingest status while visible jobs are pending or processing. The dashboard SHALL include a Jobs tab for knowledge-base-level ingestion monitoring.

#### Scenario: Displaying failed processing
- **WHEN** the latest ingest job for a visible document or a visible job monitoring row fails with an error message
- **THEN** the dashboard displays the failed state and exposes the error message in the table, status drawer, or Jobs tab as appropriate.
