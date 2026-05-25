## Context

Currently, documents are uploaded to the platform in synchronous HTTP requests, leaving ingestion jobs in a 'pending' state. We need a Celery-based asynchronous processor to pick up 'pending' `IngestJob` records and convert file content from PDF, DOCX, MD, and TXT files into small `Chunk` records to prepare them for RAG embeddings. The project uses Django 4.2+, PostgreSQL, Redis and Celery.

## Goals / Non-Goals

**Goals:**
- Reliable background job execution mechanism for parsing and chunking uploaded documents.
- Error resilience, meaning failures strictly update the job status with error reasons without crashing Celery worker loops.
- Fallback parsing approaches, specifically for PDF parsing via `fitz` falling back to `pdfplumber`.

**Non-Goals:**
- We are not directly generating embeddings (OpenAI/Ollama calls) in this change.
- We are not integrating an OCR/vision parser for scanned PDFs containing only images; that is out of scope for the current pure-text pipeline.

## Decisions

1. **Celery Integration:** We will write a Celery shared task named `process_document_async`. We trigger this right after upload or through a scheduled beat loop (though trigger mechanisms like `.delay()` are preferred directly via the View for faster perceived response).
2. **Text Chunking Logic:** 
   - Strategy: Split by double newline `\n\n` focusing on paragraphs.
   - Restraints: Chunk range falls between 100 to 1000 characters. 
   - Overlap/Merge: Chunks smaller than 100 merge with subsequent ones. Above 1000 chars get hard-sliced (by length or delimiter).
3. **ORM State Management:** Use the `IngestJob` model to transactionally trace state. 
   - START: `processing`
   - SUCCESS: `completed`
   - FAILURE: `failed` + record error messages.
4. **Library selections:** `PyMuPDF` (`fitz`) offers robust high-speed PDF text scraping. `python-docx` is the standard robust library for OpenXML words docs.

## Risks / Trade-offs

- **Memory Consumption:** Large PDF parsing can bloat memory in workers. 
  - *Mitigation*: Process pages as streams/iterators where possible, and run background worker with memory constraints via docker limits. 
- **Lost tasks (Worker death):** 
  - *Mitigation*: Proper `acks_late=True` and Celery configuration can restart unacknowledged jobs. However, standard Django transactions will ensure database integrity initially.
