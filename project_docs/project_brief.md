# Project Brief: Metadata Extraction & Deduplication System

## 1. Executive Summary
This project aims to build a robust pipeline for processing large volumes of financial documents. Key capabilities include extracting structured metadata (entities, amounts, dates) from heterogeneous file formats and implementing an intelligent deduplication system that can distinguish between exact matches, minor formatting changes, and significant content revisions.

## 2. Problem Statement
Managing large repositories of financial documents is challenging due to:
- **Redundancy**: Multiple copies of the same file (e.g., "final_v1.pdf", "final_v1_copy.pdf").
- **Version Chaos**: Difficulty tracking meaningful changes between similar documents.
- **Unstructured Data**: Valuable datapoints are locked in PDFs and images, making them unsearchable.

## 3. Goals & Objectives
- **Automated Metadata Extraction**: Convert unstructured docs into structured JSON.
- **Intelligent Deduplication**: Reduce storage costs and user confusion by flagging duplicates.
- **Versioning**: Automatically detect and link new versions of existing documents.
- **Scalability**: Design for high-throughput processing.

## 4. Technical Approach
- **Language**: Python (3.13+)
- **Dependency Management**: `uv`
- **Core Libraries**:
    - `pypdf`, `python-docx` for text extraction.
    - `sentence-transformers` for semantic embeddings.
    - `scikit-learn` for similarity metrics.
- **Deduplication Strategy**:
    1.  **Binary Hash (SHA-256)**: Fast check for exact duplicates.
    2.  **Normalized Text Hash**: Check for content identity ignoring whitespace/formatting.
    3.  **Semantic Similarity**: Embedding-based comparison for version detection.

## 5. Success Metrics
- 100% detection of exact binary duplicates.
- >95% accuracy in grouping "minor edit" versions.
- <100ms latency for hashing checks.
- Generating rich metadata for all supported file types.
