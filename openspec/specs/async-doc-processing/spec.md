## ADDED Requirements

### Requirement: Celery Configuration
The system SHALL be configured with a functioning Celery application that discovers and runs background tasks. It SHALL connect to the configured Redis broker/result backend in Docker and include mechanisms to avoid worker hangs on large files.

#### Scenario: Celery initialization
- **WHEN** the Celery app is instantiated in the Docker backend
- **THEN** it connects to the configured Redis broker backend, uses Redis for task results, auto-discovers tasks within the `knowledge_base` app, and sets `worker_prefetch_multiplier=1` to prevent queue blocking.

### Requirement: Document Parse Dispatcher
The system SHALL execute the `process_document_async` task for a given `IngestJob` ID, enforcing soft and hard time limits (10 mins and 15 mins respectively). It SHALL resolve stored document paths correctly whether they are absolute, existing relative paths, or relative to `MEDIA_ROOT`. The successful text parsing path SHALL be covered by backend regression tests that can run without a live Celery worker. After successful parsing, it SHALL hand off newly created chunks to the embedding pipeline.

#### Scenario: Successful dispatch
- **WHEN** a background task `process_document_async` begins, or backend tests trigger document processing for an uploaded `.txt` file
- **THEN** it resolves the document file path without double-prefixing `MEDIA_ROOT`, updates the `IngestJob` status to "processing", routes to the correct parsing strategy based on file extension, delegates extraction and chunking, updates `IngestJob` to "completed", saves the resulting `Chunk`s, and schedules embedding generation for those chunks. If parsing a large file (>50 pages), it SHALL record progress checkpoints.

#### Scenario: Ingestion Failure
- **WHEN** the `process_document_async` fails due to bad data or unexpected errors
- **THEN** it catches the exception and updates the `IngestJob` status to "failed" along with the error reason, ensuring the worker does not crash.

### Requirement: File Parsing Strategies
The system SHALL support reading text from `.pdf`, `.docx`, `.txt`, and `.md` formats, with explicit handling for text encoding and layout preservation. PDF parser dependencies MUST NOT prevent Django or Celery startup when an optional native library is unavailable.

#### Scenario: Extracting PDF
- **WHEN** the file is a PDF
- **THEN** it first attempts to import and extract text using `PyMuPDF` (`fitz`) at extraction time, and if that import or extraction fails, or yields garbled Chinese characters, it resorts to `pdfplumber`. The extracted text MUST be UTF-8 normalized with unprintable characters explicitly filtered.

#### Scenario: Extracting DOCX
- **WHEN** the file is a DOCX
- **THEN** it uses `python-docx` to iterate through paragraphs and extract text.

### Requirement: Intelligent Text Chunking
The system SHALL split the combined extracted string into semantic chunks optimized for RAG. It SHALL support configurable `chunk_size` limits and context buffering for code blocks.

#### Scenario: Standard paragraph chunking
- **WHEN** chunking text separated by `\n\n`
- **THEN** it yields strings based on a given `chunk_size` limit. Consecutive short strings (<100 characters) are merged. Special blocks (like code snippets) SHALL include ±1 adjacent paragraph as a context buffer.

#### Scenario: Overflow chunking
- **WHEN** a single paragraph exceeds the maximum character limit
- **THEN** it is firmly split at the threshold, ensuring no chunk stored in the database exceeds the permitted limit.
