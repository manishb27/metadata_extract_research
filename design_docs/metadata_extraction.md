# Metadata Extraction Pipeline – Technical Design

## 1. Overview

This document defines the architecture, workflow, data schema, and operational considerations for extracting metadata from uploaded documents in a financial-document processing system.

The metadata extraction pipeline converts unstructured content (PDF, DOCX, images, Excel, etc.) into a structured metadata object that enables:

* Efficient search
* Semantic retrieval
* Document categorization
* Downstream analytics
* Versioning and diffing

The system supports large-scale ingestion (thousands to millions of files).

---

## 2. Goals

1. Generate consistent metadata across heterogeneous file formats.
2. Normalize all documents into a unified internal representation.
3. Extract human-meaningful metadata (summary, doc type, entities, dates, amounts).
4. Produce chunk-level text segments for downstream diffing and search.
5. Produce embeddings for semantic indexing and similarity search.
6. Maintain metadata in a structure suitable for relational or NoSQL storage.

---

## 3. Supported File Types

### Native-text files:

* PDF (digital)
* DOC / DOCX
* TXT
* Markdown
* HTML

### OCR-based:

* Scanned PDFs
* PNG/JPG/TIFF images containing text

### Structured/tabular:

* XLS / XLSX
* CSV

### Semi-structured:

* PPT / PPTX
* Emails (.eml/.msg)

---

## 4. Pipeline Architecture

1. **File Type Detection**
2. **Raw Content Extraction**
3. **Text Normalization**
4. **Chunking (Paragraph-based segmentation)**
5. **Metadata Extraction (LLM)**
6. **Entity Extraction (LLM or rule-based)**
7. **Keyword/Topic Extraction**
8. **Embedding Generation**
9. **Metadata Storage**

---

## 5. Step-by-Step Pipeline

### Step 1: File Type Detection

Use MIME type + file extension + header inspection.

Output:

```json
{ "file_type": "pdf" }
```

---

### Step 2: Text Extraction

#### PDF:

* Native PDFs: use pdftotext or PDFMiner.
* Scanned PDFs: OCR via Textract / DocumentAI / Tesseract.

#### DOCX:

* python-docx / LibreOffice headless conversion.

#### Excel:

* Extract tables + convert relevant areas to text blocks.

#### PPTX:

* Extract slide titles, bullet points, speaker notes.

Output:

```json
{ "raw_text": "....", "raw_tables": [...] }
```

---

### Step 3: Text Normalization

Includes:

* Unicode normalization (NFC)
* Whitespace trimming
* Removal of headers/footers
* Lowercasing (optional for dedup)
* Layout normalization

Output:

```json
{ "normalized_text": "clean text..." }
```

---

### Step 4: Chunking

Chunk using:

* Paragraph boundaries
* Double newlines
* Section headings
* Bullet point groups

Chunk size target: **150–300 tokens**.

Output:

```json
{
  "chunks": [
    { "chunk_id": "v1-1", "paragraph_no": 1, "text": "..." },
    { "chunk_id": "v1-2", "paragraph_no": 2, "text": "..." }
  ]
}
```

---

### Step 5: Metadata Extraction (LLM)

Prompt categories:

* Summary (short and long)
* Document type
* Purpose
* Key topics
* Important sections

LLM output example:

```json
{
  "summary": "This document summarizes Q4 financials for ABC Corp...",
  "document_type": "financial_statement",
  "domain": "corporate_finance"
}
```

---

### Step 6: Entity Extraction

Extract:

* Organizations
* People
* Dates
* Monetary amounts
* Currencies
* Products/services
* Legal clauses

Output:

```json
{
  "entities": {
    "organizations": ["ABC Corp"],
    "dates": ["2024-03-31"],
    "amounts": [{"value": 1020000, "currency": "USD"}]
  }
}
```

---

### Step 7: Keyword & Topic Extraction

Use:

* TF-IDF
* Keyphrase extraction
* LLM-assisted extraction

Output:

```json
{
  "keywords": ["operating profit", "net income", "Q4 results"],
  "topics": ["revenue", "expenses"]
}
```

---

### Step 8: Embedding Generation

Two embedding layers:

1. **Summary embedding** → used for metadata-level search.
2. **Chunk embeddings** → used for deep retrieval, question answering, diffing.

Store embeddings in:

* pgvector
* Pinecone
* Weaviate
* Milvus

---

### Step 9: Metadata Storage

Recommended schema (Postgres JSONB + columns):

```json
{
  "file_id": "...",
  "version": 1,
  "file_name": "...",
  "summary": "...",
  "document_type": "...",
  "domain": "...",
  "keywords": [...],
  "entities": {...},
  "chunks": [...],
  "embeddings": {
    "summary_embedding": [...],
    "chunk_embeddings": [...]
  }
}
```

---

## 10. Performance & Scalability

* Use asynchronous workers for LLM calls
* Parallelize text extraction and chunking
* Batch embeddings
* Index metadata fields for fast filtering

---

## 11. Error Handling

* OCR fallback logic
* Corrupted file detection
* Partial extraction failures
* Version rollback if metadata write fails
