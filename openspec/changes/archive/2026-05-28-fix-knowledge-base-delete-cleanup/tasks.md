## 1. Backend Cleanup

- [x] 1.1 Add a safe helper for collecting and deleting knowledge-base document media files under `MEDIA_ROOT`.
- [x] 1.2 Override knowledge-base deletion to collect file paths before database deletion and remove the per-KB media directory after cleanup.

## 2. Verification

- [x] 2.1 Add a regression test that deletes a knowledge base with document/version file references and verifies database and media cleanup.
- [x] 2.2 Run targeted backend tests for knowledge-base deletion cleanup.
