## MODIFIED Requirements

### Requirement: Document Parse Dispatcher
The system SHALL execute the `process_document_async` task for a given `IngestJob` ID, enforcing soft and hard time limits (10 mins and 15 mins respectively). It SHALL resolve stored document paths correctly whether they are absolute, existing relative paths, or relative to `MEDIA_ROOT`. The successful text parsing path SHALL be covered by backend regression tests that can run without a live Celery worker.

#### Scenario: Successful dispatch
- **WHEN** backend tests trigger document processing for an uploaded `.txt` file
- **THEN** the tests verify `process_document_async` resolves the file path, updates the `IngestJob` status to "completed", and saves at least one resulting `Chunk`.
