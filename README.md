# Metadata Extraction & Deduplication System

A robust pipeline for processing, extracting metadata from, and deduplicating financial documents.

## Project Structure

```
├── data/                  # Test data directory
├── dedupl/                # Core python package
│   ├── core.py            # Hashing, chunking, and similarity logic
│   ├── llm.py             # LLM integration (Groq)
│   └── tests/             # Unit tests
├── design_docs/           # Technical design specifications
├── logs/                  # Execution logs
├── notebooks/             # Jupyter notebooks for interactive testing
├── project_docs/          # Management docs (Brief, Changelog, Decision Log)
├── scripts/               # Utility scripts (e.g., detailed testing)
└── README.md
```

## Setup

This project uses `uv` for dependency management.

```bash
# Install dependencies
uv sync
```

## Usage

### 1. Running Tests
You can run the detailed deduplication test script:

```bash
uv run python scripts/run_detailed_test.py
```
This will generate a log file in `logs/`.

To run unit tests:
```bash
uv run python -m unittest dedupl/tests/test_core.py
uv run python -m unittest dedupl/tests/test_llm.py
```

### 2. Library Usage
```python
from dedupl import get_file_hash, Deduplicator

# Hashing
h = get_file_hash("data/doc_v1.txt")

# Semantic Similarity
deduper = Deduplicator()
emb = deduper.get_embedding("some text")
```

## Documentation
- [Metadata Extraction Design](design_docs/metadata_extraction.md)
- [Deduplication Design](design_docs/deduplication_versioning.md)
- [Project Brief](project_docs/project_brief.md)
