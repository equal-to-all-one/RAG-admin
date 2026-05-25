## 1. Project Dependencies

- [x] 1.1 Add `pymupdf`, `pdfplumber`, and `python-docx` to `backend/requirements.txt`
- [x] 1.2 Verify `celery` and `redis` exist effectively through `dvadmin3-celery`
- [x] 1.3 Update `backend/application/celery.py` to set `worker_prefetch_multiplier=1`

## 2. Text Parsing and Chunking

- [x] 2.1 Create `backend/application/knowledge_base/parsers.py` utility module
- [x] 2.2 Implement chunking logic tracking `chunk_index` and page info (paragraphs first, split > limit by sentences, merge <100)
- [x] 2.3 Implement configurable `chunk_size` (default 500) and code block context buffer (±1 adj paragraph)
- [x] 2.4 Implement text normalization (UTF-8, drop unprintable chars)
- [x] 2.5 Implement `.txt` and `.md` file reader
- [x] 2.6 Implement `.docx` file reader using `python-docx`
- [x] 2.7 Implement `.pdf` reader using `PyMuPDF` with `pdfplumber` fallback, including pagination checkpointing (every 50 pages)

## 3. Celery Tasks

- [x] 3.1 Create `backend/application/knowledge_base/tasks.py`
- [x] 3.2 Define `process_document_async(job_id)` task using `@shared_task(bind=True, max_retries=3, default_retry_delay=180, soft_time_limit=600, time_limit=900)`
- [x] 3.3 Link the parser and chunking logic inside `process_document_async`
- [x] 3.4 Process text, instantiate and bulk-save `Chunk` records
- [x] 3.5 Update `IngestJob` status locally (pending -> processing -> completed/failed) with error reasoning

## 4. API Trigger Integration

- [x] 4.1 Update `backend/application/knowledge_base/views.py`
- [x] 4.2 Modify `DocumentViewSet.upload` to call `process_document_async.delay(job.id)` after file save and initial commit. 
