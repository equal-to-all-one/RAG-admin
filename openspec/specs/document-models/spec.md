## Purpose
Define models representing Document, DocumentVersion, IngestJob, and Chunk for RAG features.

## Requirements

### Requirement: Document Entity Models
The system MUST provide database models to represent Document, DocumentVersion, IngestJob, and Chunk entities to support a RAG-oriented knowledge base layout. Chunk entities MUST support embedding lifecycle metadata and retrieval-ready vector storage.

#### Scenario: Registering a new file
- **WHEN** a user uploads a new file payload and associates it with a Knowledge Base ID
- **THEN** the system creates a `Document` record linked to the Knowledge Base, and a first `DocumentVersion` linked to the Document, with an `IngestJob` initialized in a `pending` state.

#### Scenario: Storing document text blocks
- **WHEN** a document processing worker completes text parsing
- **THEN** it inserts `Chunk` database rows associated with the document and initializes embedding lifecycle metadata so chunks can be embedded after parsing.

#### Scenario: Storing chunk embeddings
- **WHEN** embedding generation succeeds for a chunk
- **THEN** the system stores the vector embedding, embedding model metadata, and completed embedding status on the chunk or equivalent embedding tracking model.
