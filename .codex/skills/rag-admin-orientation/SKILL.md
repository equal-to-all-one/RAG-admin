---
name: rag-admin-orientation
description: Recover context for this RAG-admin project. Use when Codex is asked to understand the project goals, summarize what exists, identify gaps, onboard a new session, plan the next OpenSpec change, or explain how the Django/Vue knowledge-base and RAG work fits together.
---

# RAG Admin Orientation

## First Pass

Read only what is needed to answer the user, in this order:

1. `CLAUDE.md`
2. `docs/future-development-guide.md`
3. Active OpenSpec changes under `openspec/changes/`
4. Stable specs under `openspec/specs/`
5. Relevant code under `backend/application/knowledge_base/` and `web/src/views/knowledge_base/`

If Git commands fail with dubious ownership, report that and continue with filesystem reads.

## Project Shape

This repository is a Django-Vue3-Admin fork extended into an enterprise knowledge-base and RAG/customer-service platform.

Base platform:
- Django 4.2 + DRF + SimpleJWT
- Vue 3 + TypeScript + Vite + Element Plus + fast-crud
- RBAC menus, roles, users, button permissions, column permissions

RAG extension target:
- Knowledge-base management
- Document upload and async parsing
- Chunking, embedding, vector search
- LLM answer generation with citations
- Conversation history
- Task monitoring

## Current Implementation Snapshot

Backend RAG code lives in `backend/application/knowledge_base/`.

Implemented:
- `KnowledgeBase`, `Document`, `DocumentVersion`, `IngestJob`, `Chunk`
- Knowledge-base CRUD viewsets and serializers
- Document upload validation and persistence
- Celery task `process_document_async(job_id)`
- PDF, DOCX, TXT, and MD extraction utilities
- Basic chunk creation

Frontend RAG code lives in `web/src/views/knowledge_base/`.

Implemented:
- Knowledge-base portal list/create/edit/delete
- Placeholder dashboard with tabs for documents, Q&A pairs, settings

Not yet complete:
- Real document dashboard UI
- Embedding generation
- pgvector-backed retrieval
- Chat/conversation models and APIs
- Q&A frontend
- Citation display
- Task monitoring UI
- Automated tests for ingestion and API routes

## Known Friction

Check API paths before implementing frontend calls. Backend currently includes:

`path("api/knowledge_base/", include("application.knowledge_base.urls"))`

and the nested router registers:

`knowledge_base` and `document`

So actual endpoints may be `/api/knowledge_base/knowledge_base/` and `/api/knowledge_base/document/`, while existing frontend code calls `/api/knowledge_base/`. Verify this before changing behavior.

## Useful Reference

For a compact roadmap and code map, read `docs/future-development-guide.md`.
