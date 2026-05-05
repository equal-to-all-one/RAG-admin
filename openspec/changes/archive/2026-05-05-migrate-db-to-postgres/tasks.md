## 1. Backend Configuration

- [x] 1.1 Add `psycopg2-binary` to `backend/requirements.txt`
- [x] 1.2 Update `backend/application/settings.py` to change `DATABASES['default']['ENGINE']` to `django.db.backends.postgresql`
- [x] 1.3 Update environment variables reading logic in `backend/application/settings.py` to support standard Postgres properties (Host, Port, Database, User, Password)

## 2. Docker & Infrastructure Updates

- [x] 2.1 Update `docker-compose.yml` to define a `postgres` service using the `pgvector/pgvector:pg15` image with proper environment variables and mounted volumnes.
- [x] 2.2 Update Django service blocks in `docker-compose.yml` to depend on `postgres` instead of `mysql`.
- [x] 2.3 Modify the `backend/docker_start.sh` or initialization scripts if they hardcode references to MySQL wait scripts.

## 3. Testing and Migrations

- [x] 3.1 Spin up the Docker stack with `docker-compose up -d postgres` and ensure it runs properly.
- [x] 3.2 Run Django makemigrations and migrate to verify the integration successfully establishes database schemas in PostgreSQL.
- [x] 3.3 Update any relevant configuration templates (like `conf/env.example.py` or `.env`) to reflect Postgres settings.