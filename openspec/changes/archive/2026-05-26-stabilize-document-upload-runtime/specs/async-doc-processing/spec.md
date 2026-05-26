## MODIFIED Requirements

### Requirement: Celery Configuration
The system SHALL be configured with a functioning Celery application that discovers and runs background tasks. It SHALL connect to the configured Redis broker/result backend in Docker and include mechanisms to avoid worker hangs on large files.

#### Scenario: Celery initialization
- **WHEN** the Celery app is instantiated in the Docker backend
- **THEN** it connects to the configured Redis broker backend, uses Redis for task results, auto-discovers tasks within the `knowledge_base` app, and sets `worker_prefetch_multiplier=1` to prevent queue blocking.

### Requirement: File Parsing Strategies
The system SHALL support reading text from `.pdf`, `.docx`, `.txt`, and `.md` formats, with explicit handling for text encoding and layout preservation. PDF parser dependencies MUST NOT prevent Django or Celery startup when an optional native library is unavailable.

#### Scenario: Extracting PDF
- **WHEN** the file is a PDF
- **THEN** it first attempts to import and extract text using `PyMuPDF` (`fitz`) at extraction time, and if that import or extraction fails, or yields garbled Chinese characters, it resorts to `pdfplumber`. The extracted text MUST be UTF-8 normalized with unprintable characters explicitly filtered.

### Requirement: Document Parse Dispatcher
The system SHALL execute the `process_document_async` task for a given `IngestJob` ID, enforcing soft and hard time limits (10 mins and 15 mins respectively). It SHALL resolve stored document paths correctly whether they are absolute, existing relative paths, or relative to `MEDIA_ROOT`.

#### Scenario: Successful dispatch
- **WHEN** a background task `process_document_async` begins
- **THEN** it resolves the document file path without double-prefixing `MEDIA_ROOT`, updates the `IngestJob` status to "processing", routes to the correct parsing strategy based on file extension, delegates extraction and chunking, updates `IngestJob` to "completed", and saves the resulting `Chunk`s. If parsing a large file (>50 pages), it SHALL record progress checkpoints.
