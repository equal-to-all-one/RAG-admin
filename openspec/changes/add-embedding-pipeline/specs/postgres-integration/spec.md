## MODIFIED Requirements

### Requirement: Connect to PostgreSQL Runtime
The application MUST support connecting to a PostgreSQL 15+ database using the `psycopg2-binary` driver. The PostgreSQL runtime MUST support the pgvector extension for vector embedding storage and retrieval.

#### Scenario: App boots and connects
- **WHEN** the application starts with valid credentials targeting a Postgres instance
- **THEN** the Django application successfully connects to the database and can use pgvector-backed schema objects after migrations are applied.

### Requirement: Provision PostgreSQL locally
The local Docker orchestration tools MUST provision a PostgreSQL database service running on the standard PostgreSQL port (5432) with pgvector available.

#### Scenario: Docker compose up
- **WHEN** the developer runs `docker-compose up -d`
- **THEN** a PostgreSQL container with pgvector support starts up and is ready to accept connections.
