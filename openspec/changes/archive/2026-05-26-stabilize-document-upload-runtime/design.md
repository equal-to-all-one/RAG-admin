## Overview

This is a runtime stabilization change for the already-built document dashboard and upload API. The implementation keeps the existing endpoint paths and data models, but makes the backend behavior match the Docker-based development environment and the dvadmin frontend request contract.

## Key Decisions

- Use the existing `REDIS_URL` and `CELERY_BROKER_DB` settings for both Celery broker and result backend so the Docker worker connects to Redis consistently.
- Lazy-import `fitz` inside PDF extraction so an incompatible PyMuPDF native library does not prevent Django or Celery from starting.
- Preserve the `pdfplumber` fallback path for PDFs whenever PyMuPDF import or extraction fails.
- Treat stored relative file paths as already usable when they exist, and prepend `MEDIA_ROOT` only when necessary.
- Use `DetailResponse` and `ErrorResponse` for custom document actions so the frontend receives `{ code, data, msg }`.

## Verification

- Rebuild and start Docker backend services: PostgreSQL, Redis, Django, and Celery.
- Run Django system checks in the container.
- Start local Vite frontend with `web/.env` pointing to `http://127.0.0.1:18000`.
- Login through the browser and upload a `.txt` document from `/knowledge_base/dashboard?id=<kb_id>`.
- Confirm the browser receives successful document API responses, the dashboard shows `Completed`, Celery logs successful processing, and at least one `Chunk` is created.
