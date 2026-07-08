"""
Embedding engine for semantic matching.
"""

import numpy as np
from sentence_transformers import SentenceTransformer

from app.exceptions import TalentMatchException


class EmbeddingEngine:
    """
    Singleton Embedding Engine managing the SentenceTransformer model.
    Loads the all-MiniLM-L6-v2 model exactly once.
    Provides batch encoding and numpy-based cosine similarity.
    """

    _instance = None
    _model = None

    def __new__(cls) -> "EmbeddingEngine":
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._initialize()
        return cls._instance

    def _initialize(self) -> None:
        try:
            # CPU compatible by default if no GPU is available.
            # all-MiniLM-L6-v2 is lightweight and fast.
            self._model = SentenceTransformer("all-MiniLM-L6-v2")
        except Exception as e:
            raise TalentMatchException(f"Failed to load SentenceTransformer: {e}") from e

    def encode(self, texts: list[str]) -> np.ndarray:
        """
        Encode a list of texts into embeddings.
        Batched for performance.
        Returns a numpy array of shape (len(texts), 384).
        """
        if not texts:
            return np.array([])
        
        try:
            embeddings = self._model.encode(texts, convert_to_numpy=True, show_progress_bar=False)
            return embeddings
        except Exception as e:
            raise TalentMatchException(f"Failed to encode texts: {e}") from e

    def compute_similarity(self, embed1: list[float] | np.ndarray, embed2: list[float] | np.ndarray) -> float:
        """
        Compute cosine similarity between two embedding vectors using NumPy.
        Returns a float between 0.0 and 1.0 (assuming normalized embeddings, or manually clipped).
        """
        a = np.array(embed1)
        b = np.array(embed2)
        
        if a.size == 0 or b.size == 0:
            return 0.0
            
        norm_a = np.linalg.norm(a)
        norm_b = np.linalg.norm(b)
        
        if norm_a == 0 or norm_b == 0:
            return 0.0
            
        sim = np.dot(a, b) / (norm_a * norm_b)
        
        # Clamp between 0.0 and 1.0 (Cosine similarity is usually -1 to 1, 
        # but semantic textual similarity typically falls in [0, 1] for these models,
        # we clamp to be safe for our scoring math).
        return float(np.clip(sim, 0.0, 1.0))


def get_embedding_engine() -> EmbeddingEngine:
    return EmbeddingEngine()
