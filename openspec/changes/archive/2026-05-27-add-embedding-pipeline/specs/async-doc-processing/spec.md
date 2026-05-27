## MODIFIED Requirements

### Requirement: Document Parse Dispatcher
The system SHALL execute the `process_document_async` task for a given `IngestJob` ID, enforcing soft and hard time limits (10 mins and 15 mins respectively). It SHALL resolve stored document paths correctly whether they are absolute, existing relative paths, or relative to `MEDIA_ROOT`. The successful text parsing path SHALL be covered by backend regression tests that can run without a live Celery worker. After successful parsing, it SHALL hand off newly created chunks to the embedding pipeline.

#### Scenario: Successful dispatch
- **WHEN** a background task `process_document_async` begins, or backend tests trigger document processing for an uploaded `.txt` file
- **THEN** it resolves the document file path without double-prefixing `MEDIA_ROOT`, updates the `IngestJob` status to "processing", routes to the correct parsing strategy based on file extension, delegates extraction and chunking, updates `IngestJob` to "completed", saves the resulting `Chunk`s, and schedules embedding generation for those chunks. If parsing a large file (>50 pages), it SHALL record progress checkpoints.
