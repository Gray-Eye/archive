from pathlib import Path

import numpy as np


class FAISSIndex:
    def __init__(self, dim: int = 384):
        self.dim = dim
        self._index = None

    @property
    def index(self):
        if self._index is None:
            self._create_new()
        return self._index

    def _create_new(self):
        import faiss
        self._index = faiss.IndexIDMap(faiss.IndexFlatL2(self.dim))

    def add(self, embedding: np.ndarray, offer_id: int) -> None:
        if embedding.ndim == 1:
            embedding = embedding.reshape(1, -1)
        if embedding.shape[1] != self.dim:
            raise ValueError(f"Embedding dimension {embedding.shape[1]} does not match index dimension {self.dim}")
        if self._index is None:
            self._create_new()
        ids = np.array([offer_id], dtype=np.int64)
        self._index.add_with_ids(embedding, ids)

    def search(self, query_embedding: np.ndarray, k: int = 20) -> list[tuple[int, float]]:
        if self._index is None or self._index.ntotal == 0:
            return []
        if query_embedding.ndim == 1:
            query_embedding = query_embedding.reshape(1, -1)
        distances, indices = self._index.search(query_embedding, k)
        results = []
        for dist, idx in zip(distances[0], indices[0]):
            if idx == -1:
                continue
            results.append((int(idx), float(dist)))
        return results

    def save(self, path: str | Path) -> None:
        import faiss
        path = Path(path)
        path.parent.mkdir(parents=True, exist_ok=True)
        faiss.write_index(self._index, str(path))

    def load(self, path: str | Path) -> None:
        import faiss
        path = Path(path)
        if not path.exists():
            raise FileNotFoundError(f"FAISS index not found: {path}")
        self._index = faiss.read_index(str(path))

    @property
    def size(self) -> int:
        if self._index is None:
            return 0
        return self._index.ntotal


class MiniLMEmbedder:
    def __init__(self, model_name: str = "all-MiniLM-L6-v2", cache_dir: str | Path | None = None):
        self.model_name = model_name
        self.cache_dir = Path(cache_dir) if cache_dir else None
        self._model = None

    def _load_model(self):
        from sentence_transformers import SentenceTransformer
        if self.cache_dir and self.cache_dir.exists():
            self._model = SentenceTransformer(str(self.cache_dir))
        else:
            self._model = SentenceTransformer(self.model_name)

    def encode(self, text: str) -> np.ndarray:
        if self._model is None:
            self._load_model()
        return self._model.encode(text)

    def encode_batch(self, texts: list[str]) -> np.ndarray:
        if self._model is None:
            self._load_model()
        return self._model.encode(texts)
