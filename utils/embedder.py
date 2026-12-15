from functools import lru_cache
import numpy as np
from utils.config import EMBEDDING_MODEL


@lru_cache(maxsize=1)
def get_embedding_model():
    """Import and load Sentence Transformers only when embeddings are first needed."""
    from sentence_transformers import SentenceTransformer
    return SentenceTransformer(EMBEDDING_MODEL)


def embed_chunks(texts: list[str]) -> np.ndarray:
    if not texts:
        return np.empty((0, 0), dtype=np.float32)
    vectors = get_embedding_model().encode(
        texts,
        convert_to_numpy=True,
        normalize_embeddings=True,
        show_progress_bar=False,
        batch_size=32,
    )
    return np.asarray(vectors, dtype=np.float32)


def embed_query(text: str) -> np.ndarray:
    vector = get_embedding_model().encode(
        [text], convert_to_numpy=True, normalize_embeddings=True, show_progress_bar=False
    )
    return np.asarray(vector[0], dtype=np.float32)
