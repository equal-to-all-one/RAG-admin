## 1. Database and Models Setup

- [x] 1.1 Create `Document` and `DocumentVersion` models in `application/knowledge_base/models.py`.
- [x] 1.2 Create `IngestJob` and `Chunk` models in `application/knowledge_base/models.py`.
- [x] 1.3 Generate Django migrations (`python manage.py makemigrations knowledge_base`).

## 2. API Endpoints - Fundamentals

- [x] 2.1 Implement `DocumentSerializer` in the `knowledge_base` app.
- [x] 2.2 Implement `DocumentViewSet` routing base CRUD using `CustomModelViewSet`.
- [x] 2.3 Wire up URLs in `application/knowledge_base/urls.py` (if it exists, else root urls.py).

## 3. Upload & Custom Actions

- [x] 3.1 Implement custom `@action(detail=False, methods=['post'])` inside `DocumentViewSet` for the `/upload/` path.
- [x] 3.2 Add file size constraint checking in the upload handler (< 50MB).
- [x] 3.3 Add file extension checking in the upload handler (PDF, DOCX, Markdown, TXT only).
- [x] 3.4 Wire the cleanup logic inside `@action(detail=True, methods=['delete'])` (or override `destroy`) so it cascades properly.
- [x] 3.5 Implement `/status/` custom action to fetch related `IngestJob` objects.
- [x] 3.6 Implement `/versions/` custom action to fetch related `DocumentVersion` objects for a given document.
