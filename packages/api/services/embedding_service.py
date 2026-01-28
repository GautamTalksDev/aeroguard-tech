"""
Embedding Service - Generates embeddings for vector search
Supports both real embeddings (sentence-transformers) and deterministic mock embeddings
"""
import os
import hashlib
import json
from typing import List, Optional
import numpy as np

class EmbeddingService:
    def __init__(self):
<<<<<<< HEAD
        from core.config import config
        self.use_real_embeddings = config.USE_REAL_EMBEDDINGS
=======
        self.use_real_embeddings = os.getenv("USE_REAL_EMBEDDINGS", "false").lower() == "true"
>>>>>>> bcadbfbbaab7d284e24cb2f7f46a6740a3a40019
        self.embedding_model = None
        self.embedding_dim = 384  # Standard embedding dimension
        
        if self.use_real_embeddings:
            try:
                from sentence_transformers import SentenceTransformer
<<<<<<< HEAD
                model_name = config.EMBEDDING_MODEL
=======
                model_name = os.getenv("EMBEDDING_MODEL", "all-MiniLM-L6-v2")
>>>>>>> bcadbfbbaab7d284e24cb2f7f46a6740a3a40019
                self.embedding_model = SentenceTransformer(model_name)
                self.embedding_dim = self.embedding_model.get_sentence_embedding_dimension()
                print(f"Using real embeddings with model: {model_name}")
            except ImportError:
                print("sentence-transformers not available, using mock embeddings")
                self.use_real_embeddings = False
        else:
            print("Using deterministic mock embeddings")
    
    async def generate_embedding(self, text: str) -> List[float]:
        """
        Generate embedding for text
        Returns deterministic mock embedding if real embeddings not available
        """
        if self.use_real_embeddings and self.embedding_model:
            try:
                embedding = self.embedding_model.encode(text, convert_to_numpy=True)
                return embedding.tolist()
            except Exception as e:
                print(f"Embedding generation error, using mock: {e}")
                return self._generate_mock_embedding(text)
        else:
            return self._generate_mock_embedding(text)
    
    def _generate_mock_embedding(self, text: str) -> List[float]:
        """
        Generate deterministic mock embedding based on text hash
        Same text always produces same embedding
        """
        # Create deterministic hash from text
        text_hash = hashlib.sha256(text.encode('utf-8')).hexdigest()
        
        # Convert hash to seed
        seed = int(text_hash[:8], 16)
        np.random.seed(seed)
        
        # Generate normalized vector
        embedding = np.random.normal(0, 1, self.embedding_dim)
        embedding = embedding / np.linalg.norm(embedding)  # Normalize
        
        return embedding.tolist()
    
    def cosine_similarity(self, vec1: List[float], vec2: List[float]) -> float:
        """Calculate cosine similarity between two vectors"""
        vec1 = np.array(vec1)
        vec2 = np.array(vec2)
        
        dot_product = np.dot(vec1, vec2)
        norm1 = np.linalg.norm(vec1)
        norm2 = np.linalg.norm(vec2)
        
        if norm1 == 0 or norm2 == 0:
            return 0.0
        
        return float(dot_product / (norm1 * norm2))
    
    def get_embedding_dim(self) -> int:
        """Get embedding dimension"""
        return self.embedding_dim

