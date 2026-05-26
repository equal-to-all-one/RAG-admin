## MODIFIED Requirements

### Requirement: Document Entity Models
The system MUST provide database models to represent Document, DocumentVersion, IngestJob, and Chunk entities to support a RAG-oriented knowledge base layout. Chunk entities MUST support embedding lifecycle metadata and retrieval-ready vector storage.

#### Scenario: Storing document text blocks
- **WHEN** a document processing worker completes text parsing
- **THEN** it inserts `Chunk` database rows associated with the document and initializes embedding lifecycle metadata so chunks can be embedded after parsing.

#### Scenario: Storing chunk embeddings
- **WHEN** embedding generation succeeds for a chunk
- **THEN** the system stores the vector embedding, embedding model metadata, and completed embedding status on the chunk or equivalent embedding tracking model.
