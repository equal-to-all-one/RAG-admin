## Why

Uploading large documents and processing them immediately blocks the frontend and HTTP cycle, causing timeouts and poor user experience. To handle heavy operations like PDF parsing and text chunking reliably, preventing application freezes and ensuring progress tracking, we need an asynchronous document processing pipeline.

## What Changes

- Introduce a Celery task (`process_document_async`) to handle file parsing and chunking in the background.
- Implement format-specific parsers: `PyMuPDF` (`fitz`) and `pdfplumber` for PDF, `python-docx` for DOCX, and basic readers for Markdown/TXT.
- Implement an intelligent text chunking strategy focusing on paragraph boundaries, handling over-sized (>1000 chars) and under-sized (<100 chars) text segments.
- Integrate job state transitions updating the `IngestJob` ORM model statuses (`pending` -> `processing` -> `completed` / `failed`).
- Configure safe execution thresholds via Celery: time limits, strict prefetching, and automated retries.

## Capabilities

### New Capabilities
- `async-doc-processing`: A Celery-based worker task that manages the end-to-end ingestion and chunking of user-uploaded documentation.

### Modified Capabilities

## Impact

- **Dependencies**: New package dependencies required (e.g., `celery`, `redis`, `PyMuPDF`, `pdfplumber`, `python-docx`).
- **Infrastructure**: Demands active Redis server and Celery worker.
- **Data Models**: Will interact heavily with `Document`, `DocumentVersion`, `Chunk`, and `IngestJob` records.
