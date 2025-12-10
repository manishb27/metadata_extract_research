# Document Deduplication & Versioning – Technical Design

## 1. Overview

This document defines the approach for identifying duplicates, determining whether a file constitutes a new version, and classifying the magnitude of content changes.

This versioning system **does not use a knowledge graph**; it relies on chunk-level comparison, structural diffs, entity diffs, and semantic similarity.

---

## 2. Goals

1. Avoid redundant file uploads
2. Detect near-duplicates (formatting changes, whitespace, OCR noise)
3. Identify meaningful changes even if small
4. Assign minor vs major version numbers
5. Support large-scale ingestion efficiently
6. Provide explainability (which chunk changed and how)

---

## 3. Multi-Level Dedup Strategy

A three-tiered deduplication approach:

### Level 1: Binary Deduplication (Exact)

Compute SHA-256 of raw file bytes.

If match → identical file.

---

### Level 2: Normalized Text Deduplication (Near-Exact)

Normalize extracted text via:

* whitespace compression
* lowercase
* remove page numbers
* remove dates/timestamps
* normalize punctuation

Compute SHA-256 of normalized text.

If match → semantically identical despite formatting differences.

---

### Level 3: Semantic Similarity Deduplication

If Level 2 fails:

* Compute embedding of full text
* Compare with previous version’s embedding
* Use cosine similarity thresholds:

| Similarity | Meaning               |
| ---------- | --------------------- |
| > 0.98     | No meaningful change  |
| 0.90–0.98  | Minor semantic change |
| 0.80–0.90  | Moderate change       |
| < 0.80     | Major change          |

---

## 4. Chunk-Level Version Diffing

Even when full-document similarity is high, specific chunks may differ.

### Steps:

1. Chunk both versions (paragraph-based)
2. For each new chunk, find closest old chunk by embedding similarity
3. Classify each chunk into:

   * unchanged
   * minor edit
   * moderate edit
   * major edit

### Chunk similarity thresholds:

| Similarity | Chunk Status       |
| ---------- | ------------------ |
| > 0.99     | identical          |
| 0.95–0.99  | trivial change     |
| 0.80–0.95  | meaningful change  |
| < 0.80     | rewritten/inserted |

---

## 5. Structural Diff

For each changed chunk:

* Calculate percent token change
* Token insertions/deletions
* Sentence-level changes
* Added/removed sections

Example output:

```json
{
  "chunk_id": 12,
  "structural_change": "18% tokens modified"
}
```

---

## 6. Entity Diff

Extract entities for old and new chunks and compare:

* Monetary amount changes
* Date changes
* Company or person changes
* Obligations/commitments changing

Example output:

```json
{
  "amount_changed": true,
  "old_amount": 10000,
  "new_amount": 12500
}
```

Even one change here can be **material**, regardless of similarity score.

---

## 7. Semantic Diff (Optional LLM)

For ambiguous cases or important domains (financial clauses):

Provide the old and new chunk to an LLM:

**Prompt goal:**
Explain meaningful differences affecting obligations, responsibilities, amounts, dates, penalties, or terms.

LLM provides a human-readable diff assessment.

---

## 8. Change Importance Scoring

Combine three components:

```
importance_score =
    0.4 * semantic_change_score
  + 0.3 * entity_change_score
  + 0.3 * structural_change_score
```

Interpretation and versioning rules:

| Score     | Meaning        | Action                |
| --------- | -------------- | --------------------- |
| < 0.25    | trivial        | no new version        |
| 0.25–0.50 | minor change   | version += 0.1        |
| 0.50–0.75 | meaningful     | version += 1          |
| > 0.75    | major revision | version += 1 and flag |

---

## 9. Versioning Workflow

1. **Check binary hash**

   * if identical → discard upload

2. **Check normalized text hash**

   * if identical → treat as same version

3. **Compare semantic similarity for whole document**

   * if > 0.98 → treat as same version or minor version

4. **Run chunk-level diff**

   * identify changed chunks
   * compute importance scores

5. **Aggregate importance across all changed chunks**

   * maximum importance, or
   * weighted average (recommended)

6. **Version decision**

| Case               | Example                          | Version Update |
| ------------------ | -------------------------------- | -------------- |
| Trivial change     | whitespace, header updates       | no change      |
| Minor change       | wording changes, small edits     | 1.1 → 1.2      |
| Significant change | new values, date changes         | 1 → 2          |
| Major change       | obligations, clauses, risk terms | 2 → 3          |

---

## 10. Storage Model (No KG Used)

Recommended Postgres schema:

### documents

One logical document identity.

### document_versions

Each upload that represents a distinct version.

Columns:

* version_number
* content_hash
* normalized_hash
* uploaded_at
* is_latest

### document_chunks

Chunk per version.

### chunk_diff

Optional, store per-chunk diff results:

* embeddings
* similarity scores
* structural diff
* entity diff
* semantic diff summary

---

## 11. Performance Considerations

* Chunking enables selective reprocessing
* Only changed chunks require new embeddings
* Full-document embedding can be optionally recomputed
* Parallelize chunk comparisons using cosine similarity in vector DB
* Avoid LLM calls unless entity or semantic ambiguity exists

---

## 12. Error Handling

* OCR failure fallback
* Partial diff failure does not block version creation
* Rollback on schema write failures
* Integrity checks for missing chunks or metadata
