## ADDED Requirements

### Requirement: Knowledge Base Deletion Cleanup
The system MUST remove uploaded document files and the per-knowledge-base media directory when deleting a knowledge base. Database descendants, including documents, document versions, ingest jobs, chunks, conversations, and messages, MUST continue to be removed through the existing knowledge-base deletion flow.

#### Scenario: Delete knowledge base with uploaded documents
- **WHEN** an authenticated user deletes a knowledge base that has uploaded documents and document versions
- **THEN** the knowledge base and descendant database records are deleted, the uploaded document files for that knowledge base are removed from storage, and the knowledge-base media directory is removed.

#### Scenario: Delete knowledge base with duplicate file references
- **WHEN** a document and its initial document version reference the same uploaded file path
- **THEN** the deletion cleanup removes the file once without failing because of the duplicate reference.
