## Context

The backend is currently structured around Django but relies on an alternative database configuration (e.g. SQLite for local and potentially MySQL configured via `docker_env/mysql/`). To ensure maximum compatibility with advanced data types, better concurrency during production, and robust search capabilities if needed, we are moving the primary data store to PostgreSQL.

## Goals / Non-Goals

**Goals:**
- Replace the development and production baseline database backend to PostgreSQL.
- Ensure the Docker compose setup correctly boots up a PostgreSQL 15+ instance.
- Properly wire Django's `DATABASES` environment variables to point at the new Postgres container.
- Update documentation and Dockerfiles to reflect the new database driver (`psycopg2-binary`).

**Non-Goals:**
- We are not writing a script to extract/transform/load existing SQLite/MySQL data into Postgres. The scope is limited to configuring the project to run on PostgreSQL for fresh setups or leaving data migration out of scope.
- We will not use advanced PostgreSQL-specific extensions (like PostGIS) at this point, but basic setup must be future-proof.

## Decisions

1. **Database Driver:** `psycopg2-binary`.
   *Rationale:* This does not require local C compilation environments like the raw `psycopg2` package, which is beneficial for containerized builds and rapid local setup.
2. **PostgreSQL Version:** PostgreSQL 15 with pgvector extension (Docker image: `pgvector/pgvector:pg15`).
   *Rationale:* It's a modern, mature release providing stability and great JSONB features, and pre-packaging the `pgvector` extension saves us from writing custom Dockerfiles to compile it for RAG retrieval later.
3. **Environment Configuration:**
   *Rationale:* Keep using `.env` files via `conf/env.py` and decouple credentials from `settings.py`. We will supply variables like `DATABASE_URL` or individual host/port/user/pass variables that Django applies to `django.db.backends.postgresql`.
4. **Docker Compose Service Name:** Rename/configure docker service pointing to database to `postgres`.

## Risks / Trade-offs

- **Risk:** Existing developers dropping local data. 
  *Mitigation:* Clearly announce in the team that local DB resets are expected.
- **Risk:** Unforeseen queries using MySQL specific syntaxes (if any were hard-coded instead of ORM). 
  *Mitigation:* Rely heavily on DRF/Django ORM and test the endpoints locally to verify cross-DB compatibility.

## Migration Plan

1. Adjust `backend/application/settings.py` `DATABASES` configs to map to Postgres.
2. Update `backend/requirements.txt` to include `psycopg2-binary`.
3. Add `postgres` service to `docker-compose.yml` (and remove `mysql` if it's no longer used, unless explicitly kept). Create an initialization script if needed in `docker_env/postgres/`.
4. Run standard Django migrations `python manage.py migrate` to bootstrap the new database schema.

## Open Questions

- Should we completely remove the `docker_env/mysql/` directory and any MySQL specific setup, or leave it as an option? (*Recommendation: Remove to avoid confusion, but verify with the team.*)