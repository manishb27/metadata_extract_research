
import logging
import os
import datetime

# Add project root to path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
from dedupl import get_file_hash, get_normalized_hash, Deduplicator, chunk_text, get_chunk_hash

# Setup logging
timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
LOG_FILE = os.path.join("logs", f"testing_{timestamp}.log")

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler(LOG_FILE),
        logging.StreamHandler(sys.stdout)
    ]
)

DATA_DIR = "data"
FILES = [
    "doc_v1.txt",
    "doc_v1_copy.txt",
    "doc_v1_minor.txt",
    "doc_v2.txt"
]

def run_tests():
    logging.info("Starting Detailed Deduplication Testing")
    logging.info(f"Test Data Directory: {DATA_DIR}")
    logging.info(f"Files to test: {FILES}")

    # 1. Binary Hash Test
    logging.info("\n" + "="*50)
    logging.info("TEST 1: BINARY HASH COMPARISON")
    logging.info("="*50)
    
    file_hashes = {}
    for filename in FILES:
        path = os.path.join(DATA_DIR, filename)
        if not os.path.exists(path):
            logging.error(f"File not found: {path}")
            continue
            
        file_hash = get_file_hash(path)
        file_hashes[filename] = file_hash
        logging.info(f"File: {filename:<20} | SHA-256: {file_hash}")

    base_file = "doc_v1.txt"
    base_hash = file_hashes.get(base_file)
    
    logging.info(f"\nComparing against {base_file} ({base_hash[:8]}...):")
    for filename, h in file_hashes.items():
        if filename == base_file: continue
        match = (h == base_hash)
        status = "MATCH (Identical)" if match else "DIFFERENT"
        logging.info(f"  vs {filename:<15}: {status}")

    # 2. Normalized Hash Test
    logging.info("\n" + "="*50)
    logging.info("TEST 2: NORMALIZED TEXT HASH COMPARISON")
    logging.info("="*50)

    # Read content
    contents = {}
    for filename in FILES:
        path = os.path.join(DATA_DIR, filename)
        with open(path, 'r', encoding='utf-8') as f:
            contents[filename] = f.read()

    norm_hashes = {}
    for filename, content in contents.items():
        norm_hash = get_normalized_hash(content)
        norm_hashes[filename] = norm_hash
        logging.info(f"File: {filename:<20} | Norm Hash: {norm_hash}")

    base_norm_hash = norm_hashes.get(base_file)
    logging.info(f"\nComparing against {base_file} ({base_norm_hash[:8]}...):")
    for filename, h in norm_hashes.items():
        if filename == base_file: continue
        match = (h == base_norm_hash)
        status = "MATCH (Semantically Identical)" if match else "DIFFERENT"
        logging.info(f"  vs {filename:<15}: {status}")

    # 3. Semantic Similarity Test
    logging.info("\n" + "="*50)
    logging.info("TEST 3: SEMANTIC IMBEDDING SIMILARITY")
    logging.info("="*50)
    
    logging.info("Initializing Deduplicator model...")
    deduplicator = Deduplicator()
    logging.info("Model loaded.")

    embeddings = {}
    for filename, content in contents.items():
        logging.info(f"Generating embedding for {filename}...")
        embeddings[filename] = deduplicator.get_embedding(content)

    base_emb = embeddings.get(base_file)
    
    logging.info(f"\nCosine Similarity against {base_file}:")
    logging.info(f"{'File':<20} | {'Similarity':<10} | {'Interpretation'}")
    logging.info("-" * 50)
    
    for filename, emb in embeddings.items():
        if filename == base_file: continue
        score = deduplicator.calculate_similarity(base_emb, emb)
        
        interpretation = "UNKNOWN"
        if score > 0.99: interpretation = "Identical / Near Duplicate"
        elif score > 0.90: interpretation = "High Similarity (Minor Edits)"
        elif score > 0.50: interpretation = "Moderate Similarity"
        else: interpretation = "Low Similarity (Different Doc)"
        
        logging.info(f"{filename:<20} | {score:.4f}     | {interpretation}")

    # 4. Chunk-Level Hash Test
    logging.info("\n" + "="*50)
    logging.info("TEST 4: CHUNK-LEVEL HASH COMPARISON")
    logging.info("="*50)

    for filename in FILES:
        if filename == base_file: continue
        
        logging.info(f"\nComparing Chunks: {base_file} vs {filename}")
        
        content1 = contents[base_file]
        content2 = contents[filename]
        
        chunks1 = chunk_text(content1)
        chunks2 = chunk_text(content2)
        
        logging.info(f"  {base_file}: {len(chunks1)} chunks")
        logging.info(f"  {filename}: {len(chunks2)} chunks")
        
        # Simple set intersection for demo
        hashes1 = set(get_chunk_hash(c) for c in chunks1)
        hashes2 = set(get_chunk_hash(c) for c in chunks2)
        
        common = hashes1.intersection(hashes2)
        overlap_pct = len(common) / max(len(hashes1), 1) * 100
        
        logging.info(f"  Common Chunks: {len(common)}")
        logging.info(f"  Overlap: {overlap_pct:.1f}%")

    logging.info("\n" + "="*50)
    logging.info("TESTING COMPLETE")
    logging.info("="*50)

if __name__ == "__main__":
    run_tests()
