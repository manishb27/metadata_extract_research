# Changelog

All notable changes to this project will be documented in this file.

## [Unreleased]

## [0.1.0] - 2025-12-10

### Added
- **Deduplication Module (`dedupl`)**:
    - `core.py`: Implemented `get_file_hash`, `get_normalized_hash`, `Deduplicator` class.
    - Added `chunk_text` and `get_chunk_hash` for granular deduplicaiton.
    - `__init__.py`: Exposed core functions.
- **Testing**:
    - `test.ipynb`: Jupyter notebook for interactive testing.
    - `run_detailed_test.py`: Script for generating detailed logs (`testing.log`).
    - Added Chunk-Level testing to verify granular diffs.
    - Test Data (`data/`): Added `doc_v1.txt`, `doc_v1_copy.txt`, `doc_v1_minor.txt`, `doc_v2.txt`.
- **Documentation**:
    - `design_docs/metadata_extraction.md`: Extracted from original `docs.md`.
    - `design_docs/deduplication_versioning.md`: Extracted from original `docs.md`.
    - `project_docs/`: Added Project Brief, Decision Log, and Changelog.
- **Infrastructure**:
    - initialized project with `uv`.
    - Added dependencies: `pypdf`, `python-docx`, `sentence-transformers`, `scikit-learn`, `numpy`, `ipykernel`.

### Removed
- Original `docs.md` (split into design docs).
