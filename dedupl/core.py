import hashlib
import re
from sentence_transformers import SentenceTransformer
from sklearn.metrics.pairwise import cosine_similarity
import numpy as np

def get_file_hash(filepath: str) -> str:
    """Computes SHA-256 hash of the file content."""
    hasher = hashlib.sha256()
    with open(filepath, 'rb') as f:
        buf = f.read()
        hasher.update(buf)
    return hasher.hexdigest()

def normalize_text(text: str) -> str:
    """
    Normalizes text by:
    - Lowercasing
    - Removing punctuation
    - Collapsing whitespace
    """
    text = text.lower()
    text = re.sub(r'[^\w\s]', '', text)  # Remove punctuation
    text = re.sub(r'\s+', ' ', text).strip()  # Collapse whitespace
    return text

def get_normalized_hash(text: str) -> str:
    """Computes SHA-256 hash of normalized text."""
    norm_text = normalize_text(text)
    return hashlib.sha256(norm_text.encode('utf-8')).hexdigest()

class Deduplicator:
    def __init__(self, model_name='all-MiniLM-L6-v2'):
        self.model = SentenceTransformer(model_name)

    def get_embedding(self, text: str) -> np.ndarray:
        """Generates embedding for the given text."""
        return self.model.encode(text)

    def calculate_similarity(self, emb1: np.ndarray, emb2: np.ndarray) -> float:
        """Calculates cosine similarity between two embeddings."""
        # Reshape for sklearn if needed
        if len(emb1.shape) == 1:
            emb1 = emb1.reshape(1, -1)
        if len(emb2.shape) == 1:
            emb2 = emb2.reshape(1, -1)
        return cosine_similarity(emb1, emb2)[0][0]

def chunk_text(text: str, chunk_size: int = 500) -> list[str]:
    """
    Splits text into chunks of approximately chunk_size characters.
    Tries to split on paragraph boundaries (\n\n) first.
    """
    chunks = []
    # Split by double newline to get paragraphs
    paragraphs = text.split('\n\n')
    
    current_chunk = []
    current_length = 0
    
    for para in paragraphs:
        para = para.strip()
        if not para:
            continue
            
        # If adding this paragraph exceeds chunk size and we have content,
        # ensure we save the current chunk
        if current_length + len(para) > chunk_size and current_chunk:
            chunks.append("\n\n".join(current_chunk))
            current_chunk = []
            current_length = 0
            
        current_chunk.append(para)
        current_length += len(para) + 2 # +2 for the newline join
        
    if current_chunk:
        chunks.append("\n\n".join(current_chunk))
        
    return chunks

def get_chunk_hash(chunk_text: str) -> str:
    """Computes SHA-256 hash of a text chunk (normalized)."""
    return get_normalized_hash(chunk_text)
