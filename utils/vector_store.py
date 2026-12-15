import numpy as np


class VectorStore:
    """Temporary in-memory FAISS index over normalized embeddings."""
    def __init__(self):
        self.index = None
        self.chunks = []

    def build_index(self, embeddings, chunks):
        import faiss  # Load FAISS only when the user creates an index.
        vectors = np.asarray(embeddings, dtype=np.float32).copy()
        if vectors.ndim != 2 or len(vectors) != len(chunks) or not len(chunks):
            raise ValueError("Embeddings and chunks must be non-empty and have matching lengths.")
        faiss.normalize_L2(vectors)
        self.index = faiss.IndexFlatIP(vectors.shape[1])
        self.index.add(vectors)
        self.chunks = list(chunks)

    def search(self, query_embedding, top_k=5):
        if self.index is None or not self.chunks:
            return []
        import faiss
        query = np.asarray(query_embedding, dtype=np.float32).reshape(1, -1).copy()
        faiss.normalize_L2(query)
        count = min(max(1, int(top_k)), len(self.chunks))
        scores, indices = self.index.search(query, count)
        results = []
        for score, index in zip(scores[0], indices[0]):
            if index < 0:
                continue
            item = self.chunks[int(index)].copy()
            item["score"] = float(score)
            item["page_label"] = f"Page {item['page']}" if item.get("page") else "Page not available"
            results.append(item)
        return results

    def total_vectors(self):
        return int(self.index.ntotal) if self.index is not None else 0
