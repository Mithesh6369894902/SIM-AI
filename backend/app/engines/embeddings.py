"""Semantic Episodic Memory embedding & FAISS retrieval engine."""

import hashlib
import json
import logging
import math
import re
from typing import Sequence

try:
    import numpy as np  # type: ignore
    HAS_NUMPY = True
except Exception:
    np = None
    HAS_NUMPY = False

from app.config import settings

logger = logging.getLogger(__name__)

try:
    import faiss  # type: ignore
    HAS_FAISS = True
except Exception:
    faiss = None
    HAS_FAISS = False


class EmbeddingEngine:
    """Computes normalized semantic embeddings using SentenceTransformers with a fast deterministic fallback."""

    def __init__(self, model_name: str = settings.embedding_model):
        self.model_name = model_name
        self._st_model = None
        self._backend_name = "hashing-tfidf-384"
        self._dim = 384
        self._load_attempted = False

    def _ensure_model(self) -> None:
        if self._load_attempted:
            return
        self._load_attempted = True
        try:
            from pathlib import Path
            hf_cache = Path.home() / ".cache" / "huggingface" / "hub"
            model_slug = f"models--sentence-transformers--{self.model_name}"
            if not (hf_cache / model_slug).exists():
                raise FileNotFoundError(f"Model {self.model_name} not in local HF cache")

            from sentence_transformers import SentenceTransformer  # type: ignore

            self._st_model = SentenceTransformer(
                self.model_name, device="cpu", local_files_only=True
            )
            self._dim = int(self._st_model.get_sentence_embedding_dimension() or 384)
            self._backend_name = f"sentence-transformers:{self.model_name}"
            logger.info("Loaded SentenceTransformer model %s (dim=%d)", self.model_name, self._dim)
        except Exception as exc:
            logger.warning(
                "Falling back to deterministic local hashing embeddings (%s): %s",
                self._backend_name,
                exc,
            )
            self._st_model = None

    @property
    def backend_name(self) -> str:
        self._ensure_model()
        vec_backend = "faiss" if (HAS_FAISS and HAS_NUMPY) else ("numpy" if HAS_NUMPY else "python-cosine")
        return f"{self._backend_name}+{vec_backend}"

    def embed_text(self, text: str) -> list[float]:
        self._ensure_model()
        clean = (text or "").strip()
        if not clean:
            return [0.0] * self._dim

        if self._st_model is not None:
            vec = self._st_model.encode(clean, normalize_embeddings=True)
            return [float(x) for x in vec.tolist()]

        return self._hash_embed(clean)

    def _hash_embed(self, text: str) -> list[float]:
        """Deterministic 384-d word & bigram feature hashing fallback with L2 normalization."""
        vec = [0.0] * self._dim
        tokens = re.findall(r"[a-z0-9]+", text.lower())
        if not tokens:
            return vec

        features = list(tokens) + [f"{tokens[i]}_{tokens[i+1]}" for i in range(len(tokens) - 1)]
        for feat in features:
            digest = hashlib.blake2b(feat.encode("utf-8"), digest_size=8).digest()
            idx = int.from_bytes(digest[:4], "little") % self._dim
            sign = 1.0 if (digest[4] & 1) == 0 else -1.0
            vec[idx] += sign

        norm = math.sqrt(sum(v * v for v in vec))
        if norm > 0:
            vec = [v / norm for v in vec]
        return vec

    def search(
        self,
        query: str,
        items: Sequence[tuple[int, str | None]],
        top_k: int = 5,
    ) -> list[tuple[int, float]]:
        """Search (item_id, embedding_json) pairs using FAISS IndexFlatIP (cosine on normalized vectors)."""
        if not items:
            return []

        q_list = self.embed_text(query)
        q_dim = len(q_list)
        valid_ids: list[int] = []
        vectors: list[list[float]] = []

        for item_id, emb_json in items:
            if not emb_json:
                continue
            try:
                parsed = json.loads(emb_json)
                if isinstance(parsed, list) and len(parsed) == q_dim:
                    valid_ids.append(item_id)
                    vectors.append([float(x) for x in parsed])
            except Exception:
                continue

        if not vectors:
            return []

        k = min(top_k, len(valid_ids))
        if not HAS_NUMPY:
            scored: list[tuple[int, float]] = []
            for item_id, vec in zip(valid_ids, vectors):
                v_norm = math.sqrt(sum(x * x for x in vec)) or 1.0
                dot = sum(a * (b / v_norm) for a, b in zip(q_list, vec))
                scored.append((item_id, round(float(dot), 4)))
            scored.sort(key=lambda x: -x[1])
            return scored[:k]

        q_vec = np.array(q_list, dtype=np.float32).reshape(1, -1)
        mat = np.array(vectors, dtype=np.float32)
        norms = np.linalg.norm(mat, axis=1, keepdims=True)
        norms[norms == 0] = 1.0
        mat = mat / norms

        if HAS_FAISS:
            index = faiss.IndexFlatIP(mat.shape[1])
            index.add(mat)
            scores, indices = index.search(q_vec, k)
            results: list[tuple[int, float]] = []
            for score, idx in zip(scores[0], indices[0]):
                if idx >= 0:
                    results.append((valid_ids[int(idx)], round(float(score), 4)))
            return results

        sims = (mat @ q_vec.T).reshape(-1)
        top_idx = np.argsort(-sims)[:k]
        return [(valid_ids[int(i)], round(float(sims[int(i)]), 4)) for i in top_idx]


embedding_engine = EmbeddingEngine()
