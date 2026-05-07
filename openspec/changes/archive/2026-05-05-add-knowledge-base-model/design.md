## Context

We are extending the existing Django-Vue3-Admin project to support Retrieval-Augmented Generation (RAG) capabilities. The foundational component is the `KnowledgeBase` model, representing a collection of documents. The Django project heavily relies on Django REST Framework (`dvadmin/system`) and base models like `CoreModel`. We need to introduce the knowledge base model using these existing conventions.

## Goals / Non-Goals

**Goals:**
- Design a new model `KnowledgeBase` extending `CoreModel`.
- Design CRUD APIs and Admin views seamlessly integrating with `dvadmin`.

**Non-Goals:**
- Handling document parsing, chunking, and vector insertion (these will be separate models/tasks like `Document`, `DocumentChunk`).
- Integrating with an LLM immediately.

## Decisions

- **Location**: The model will be created in a new app `application.rag` or inside a plugin `plugins.rag`. Following the project structure, it is better to place it under `backend/dvadmin/rag` or `backend/application/rag`. Wait, let's place it in a new module, e.g., `backend/dvadmin/knowledge` or `backend/application/knowledge_base`. Let's create an app `knowledge` inside backend.
  - Decision: Create the `KnowledgeBase` model inside a new app `backend/dvadmin/knowledge` to reuse the existing `dvadmin` conventions (or under `backend/application/knowledge`). We will use `backend/application/knowledge_base`.
- **Fields**: 
  - `name`: CharField (max 255)
  - `description`: TextField
  - `visibility`: IntegerField (Visibility range)
  - `status`: IntegerField (Status)

## Risks / Trade-offs

- *App Registration*: Creating a new app requires registering it in `settings.py`. We will document this. Mitigation: Clearly mention registration in tasks.
- *Dependencies*: No new dependencies for just the model.
