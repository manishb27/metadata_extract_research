# Decision Log

This document records significant technical decisions and their rationales.

## [DR-003] Directory Structure Organization
* **Status**: Accepted
* **Date**: 2025-12-10
* **Context**: The project needed clear separation between source code, documentation, and test data.
* **Decision**: 
    - `dedupl/`: Core python package.
    - `design_docs/`: Technical design specifications.
    - `project_docs/`: Management docs (briefs, logs).
    - `data/`: Test fixtures.
* **Consequences**: improved navigability and separation of concerns.

## [DR-002] Use of `sentence-transformers` for Deduplication
* **Status**: Accepted
* **Date**: 2025-12-10
* **Context**: We need a way to detect documents that are semantically similar but not identical textually (e.g., rewritten intro).
* **Decision**: Use `sentence-transformers` (model: `all-MiniLM-L6-v2`) to generate dense vector embeddings.
* **Consequences**: 
    - **Pros**: High quality semantic comparison, handles paraphrasing.
    - **Cons**: Adds dependency (~100MB model download), slower than simple hashing.

## [DR-001] Adoption of `uv` for Dependency Management
* **Status**: Accepted
* **Date**: 2025-12-10
* **Context**: Need a fast, reliable package manager for Python.
* **Decision**: Use `uv` instead of standard pip/poetry.
* **Consequences**: Faster installs and resolution, modern workflow.
