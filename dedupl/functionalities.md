# 1. High-Level Deduplication Pipeline Functions

Your dedup/versioning system needs these core capabilities:

1. **File Identification**
2. **Content Extraction & Normalization**
3. **Hash-Based Deduplication (Exact & Near-Exact)**
4. **Semantic Similarity Detection**
5. **Chunk-Level Comparison**
6. **Structural Diffing**
7. **Entity-Level Diffing**
8. **Semantic Diff (LLM-assisted)**
9. **Change Scoring & Version Decisioning**
10. **Version Registration & Storage**

Each of these can be its own function, or grouped into microservices depending on scale.

---

# 2. Required Functions (with Definitions)

Below is the exact taxonomy of functions you will need.

---

# A. File Ingestion Functions

### **1. detect_file_type(file_bytes)**

Purpose: Identify file type (PDF, DOCX, image, etc.)
Output:

```json
{ "file_type": "pdf" }
```

### **2. extract_raw_text(file_bytes, file_type)**

Purpose: Convert file into raw text (OCR if needed).
Output:

```json
{ "raw_text": "...", "extraction_metadata": {...} }
```

### **3. normalize_text(raw_text)**

Purpose: Produce stable text for dedup checks:

* collapse whitespace
* remove headers/footers
* lowercase
* strip page numbers
  Output:

```json
{ "normalized_text": "cleaned..." }
```

These three functions prepare the document for deduplication logic.

---

# B. Hash-Based Deduplication Functions

### **4. compute_binary_hash(file_bytes)**

Exact duplicate detection using SHA-256.

### **5. compute_text_hash(normalized_text)**

Near-duplicate detection.

Used to avoid false duplicates due to formatting differences.

---

### **6. check_existing_hashes(binary_hash, text_hash)**

Purpose: Query the DB and find:

* exact duplicates
* near duplicates
* previously processed versions

Output:

```json
{
  "match_type": "exact" | "near" | "none",
  "existing_version_id": "optional"
}
```

---

# C. Semantic Deduplication Functions

### **7. generate_document_embedding(normalized_text)**

Purpose: Get embedding for the whole document.

### **8. compute_semantic_similarity(new_embedding, old_embedding)**

Cosine similarity check.

Output:

```json
{ "similarity": 0.92 }
```

Used to determine if content change is meaningful even when hashes differ.

---

# D. Chunking and Chunk-Level Comparison Functions

### **9. chunk_document(normalized_text)**

Chunk by paragraphs/sections.

Output:

```json
{
  "chunks": [
    { "id": 1, "text": "..." },
    { "id": 2, "text": "..." }
  ]
}
```

### **10. embed_chunks(chunks)**

Return embeddings for each chunk.

### **11. match_chunks(new_chunks, old_chunks)**

Purpose: For each new chunk, find the closest old chunk using embedding similarity.

Output:

```json
{
  "chunk_pairs": [
    { "new_chunk_id": 2, "old_chunk_id": 1, "similarity": 0.83 }
  ]
}
```

---

# E. Structural Diff Functions

### **12. compute_structural_diff(old_chunk_text, new_chunk_text)**

Token-level comparison:

* percent changed
* lines added/deleted

Output example:

```json
{
  "change_percent": 0.32,
  "added_tokens": 12,
  "removed_tokens": 5
}
```

---

# F. Entity-Level Diff Functions

### **13. extract_entities(chunk_text)**

Purpose: Identify financial entities (amounts, dates, companies, etc.)

### **14. compare_entities(old_entities, new_entities)**

Purpose: Detect if any key financial/contractual data changed.

Output:

```json
{
  "entity_change_score": 0.7,
  "diff": { "amount_changed": true }
}
```

Entity diff is **critical** even when structural changes are minimal.

---

# G. Semantic Diff (LLM-Assisted)

### **15. llm_compare_chunks(old_text, new_text)**

Used only when:

* similarity is moderate, OR
* meaningful entities changed

Output:

```json
{
  "semantic_change_score": 0.8,
  "summary": "Payment obligation changed from 10k to 15k."
}
```

---

# H. Change Importance Scoring Functions

### **16. compute_change_importance(structural_diff, entity_diff, semantic_diff)**

Weighted scoring:

```
importance = 
  0.4 * semantic_change +
  0.3 * entity_change +
  0.3 * structural_change
```

### **17. aggregate_importance(all_chunk_scores)**

Compute overall version importance based on:

* max score
* average score
* weighted average (recommended)

---

# I. Versioning Decision Functions

### **18. decide_version_action(importance_score, semantic_similarity, hash_comparison)**

Rules example:

* identical → skip version
* trivial → minor (1.0 → 1.1)
* meaningful → major (1 → 2)
* critical → major + flag

Returns:

```json
{
  "action": "ignore" | "minor" | "major",
  "new_version_number": 2.0
}
```

---

# J. Persistence Functions

### **19. register_new_version(document_id, version_number, hashes, embeddings)**

Create new version entry.

### **20. store_chunk_data(version_id, chunk_data)**

Store chunk text, embeddings, and diffs.

### **21. update_latest_version_flag(document_id, version_id)**

Mark the version as the newest.

---

# 3. Summary of All Required Functions

Below is a final consolidated list:

### **Extraction**

1. detect_file_type
2. extract_raw_text
3. normalize_text

### **Hash Dedup**

4. compute_binary_hash
5. compute_text_hash
6. check_existing_hashes

### **Semantic Dedup**

7. generate_document_embedding
8. compute_semantic_similarity

### **Chunking & Embeddings**

9. chunk_document
10. embed_chunks
11. match_chunks

### **Diffing**

12. compute_structural_diff
13. extract_entities
14. compare_entities
15. llm_compare_chunks

### **Scoring**

16. compute_change_importance
17. aggregate_importance

### **Version Control**

18. decide_version_action
19. register_new_version
20. store_chunk_data
21. update_latest_version_flag

---

# 4. Optional Extended Functions (If You Want More Robustness)

### **22. detect_sensitive_changes()**

Flags critical financial/legal text.

### **23. classify_change_type()**

Categorizes change as:

* financial
* legal
* formatting
* editorial
* compliance

### **24. detect_repeated_uploads_by_same_user()**

User-specific duplicate-check logic.

### **25. extract_document_key()**

Generates a **business key** for identifying logical documents.

