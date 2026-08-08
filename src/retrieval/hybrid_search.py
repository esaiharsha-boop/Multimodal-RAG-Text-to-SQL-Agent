"""
Hybrid Retrieval Engine (Dense Embeddings + Sparse BM25 + Reciprocal Rank Fusion RRF).
Provides high-precision document search combining semantic similarity with exact keyword matching.
"""

import numpy as np
from typing import List, Dict, Any
from rank_bm25 import BM25Okapi
from sentence_transformers import SentenceTransformer

class HybridRetriever:
    def __init__(self, model_name: str = "all-MiniLM-L6-v2"):
        print(f"Loading SentenceTransformer embedding model '{model_name}'...")
        self.encoder = SentenceTransformer(model_name)
        self.chunks: List[Dict[str, Any]] = []
        self.embeddings: np.ndarray = None
        self.bm25: BM25Okapi = None

    def index_documents(self, chunks: List[Dict[str, Any]]):
        """
        Build dense vector embeddings and BM25 index over input document chunks.
        """
        if not chunks:
            return

        self.chunks = chunks
        contents = [c["content"] for c in chunks]

        # 1. Dense Vector Embeddings
        print(f"Generating dense embeddings for {len(chunks)} chunks...")
        self.embeddings = self.encoder.encode(contents, show_progress_bar=False, normalize_embeddings=True)

        # 2. Sparse BM25 Index
        tokenized_corpus = [doc.lower().split() for doc in contents]
        self.bm25 = BM25Okapi(tokenized_corpus)
        print("✅ Hybrid Indexing Completed!")

    def search(self, query: str, top_k: int = 5, dense_weight: float = 0.5) -> List[Dict[str, Any]]:
        """
        Execute Hybrid Search using Reciprocal Rank Fusion (RRF).
        RRF_Score = 1/(60 + Rank_dense) + 1/(60 + Rank_bm25)
        """
        if not self.chunks or self.embeddings is None:
            return []

        # 1. Dense Vector Search (Cosine Similarity)
        query_embedding = self.encoder.encode([query], normalize_embeddings=True)[0]
        dense_scores = np.dot(self.embeddings, query_embedding)
        dense_ranks = np.argsort(dense_scores)[::-1]

        # 2. Sparse BM25 Search
        tokenized_query = query.lower().split()
        bm25_scores = self.bm25.get_scores(tokenized_query)
        bm25_ranks = np.argsort(bm25_scores)[::-1]

        # 3. Reciprocal Rank Fusion (RRF)
        rrf_scores = np.zeros(len(self.chunks))
        k_const = 60

        for rank, idx in enumerate(dense_ranks):
            rrf_scores[idx] += dense_weight * (1.0 / (k_const + rank + 1))

        for rank, idx in enumerate(bm25_ranks):
            rrf_scores[idx] += (1.0 - dense_weight) * (1.0 / (k_const + rank + 1))

        top_indices = np.argsort(rrf_scores)[::-1][:top_k]

        results = []
        for idx in top_indices:
            chunk_copy = self.chunks[idx].copy()
            chunk_copy["rrf_score"] = round(float(rrf_scores[idx]), 6)
            chunk_copy["dense_score"] = round(float(dense_scores[idx]), 4)
            chunk_copy["bm25_score"] = round(float(bm25_scores[idx]), 4)
            results.append(chunk_copy)

        return results

if __name__ == "__main__":
    from src.ingestion.parser import DocumentParser
    parser = DocumentParser()
    chunks = parser.parse_file("sample_data/Q3_Financial_Performance_Report.txt")
    
    retriever = HybridRetriever()
    retriever.index_documents(chunks)
    
    results = retriever.search("Cloud Infrastructure revenue in Q3", top_k=2)
    print("Search Results:")
    for r in results:
        print(f"RRF: {r['rrf_score']} | Page {r['page_number']} | {r['content'][:100]}...")
