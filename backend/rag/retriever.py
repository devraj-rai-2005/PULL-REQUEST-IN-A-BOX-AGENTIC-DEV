from pathlib import Path
from typing import Any, Dict, List
import google.genai as genai
from qdrant_client import QdrantClient
from qdrant_client.http import models as qmodels
from rank_bm25 import BM25Okapi

from backend.config.settings import get_settings
from backend.core.logging import logger
from backend.rag.parser import ASTCodeParser, CodeChunk

settings = get_settings()


class HybridCodeRetriever:
    """
    Combines BM25 token matching with Qdrant dense vector search 
    using 3072-dimensional Gemini embeddings.
    """

    def __init__(self, workspace_path: Path):
        self.workspace_path = workspace_path
        self.parser = ASTCodeParser()
        self.gemini_client = genai.Client(api_key=settings.GEMINI_API_KEY)
        
        # Local embedded/in-memory or networked Qdrant
        self.qdrant = QdrantClient(host=settings.QDRANT_HOST, port=settings.QDRANT_PORT)
        self.collection_name = f"{settings.QDRANT_COLLECTION}_{abs(hash(str(workspace_path))) % 10000}"
        
        self.chunks: List[CodeChunk] = []
        self.bm25: BM25Okapi | None = None

    def _get_embedding(self, text: str) -> List[float]:
        """Calculates 3072-dimensional embedding via gemini-embedding-001."""
        response = self.gemini_client.models.embed_content(
            model=settings.GEMINI_EMBEDDING_MODEL,
            contents=text,
        )
        # google-genai returns a list of ContentEmbedding objects
        return response.embeddings[0].values

    def index_workspace(self) -> int:
        """Parses repository, provisions Qdrant index, and computes vectors."""
        self.chunks.clear()
        
        # 1. Discover and parse all Python files
        for py_file in self.workspace_path.rglob("*.py"):
            if any(p.startswith((".", "venv", "__pycache__")) for p in py_file.parts):
                continue
            file_chunks = self.parser.parse_python_file(py_file, relative_to=self.workspace_path)
            self.chunks.extend(file_chunks)

        if not self.chunks:
            logger.warn("No code chunks parsed from workspace", path=str(self.workspace_path))
            return 0

        # 2. Build BM25 Index
        corpus = [f"{c.file_path} {c.symbol_name} {c.content}".lower().split() for c in self.chunks]
        self.bm25 = BM25Okapi(corpus)

        # 3. Create or Reset Qdrant Collection with 3072-D Vector Shape
        self.qdrant.recreate_collection(
            collection_name=self.collection_name,
            vectors_config=qmodels.VectorParams(
                size=3072,  # Strict shape for gemini-embedding-001
                distance=qmodels.Distance.COSINE,
            ),
        )

        # 4. Ingest Chunks & Embeddings into Qdrant
        points: List[qmodels.PointStruct] = []
        for idx, chunk in enumerate(self.chunks):
            embed_text = f"File: {chunk.file_path}\nSymbol: {chunk.symbol_name}\nCode:\n{chunk.content}"
            vector = self._get_embedding(embed_text)
            
            points.append(
                qmodels.PointStruct(
                    id=idx,
                    vector=vector,
                    payload={
                        "chunk_id": chunk.chunk_id,
                        "file_path": chunk.file_path,
                        "symbol_name": chunk.symbol_name,
                        "symbol_type": chunk.symbol_type,
                        "start_line": chunk.start_line,
                        "end_line": chunk.end_line,
                        "content": chunk.content,
                    },
                )
            )

        self.qdrant.upsert(collection_name=self.collection_name, points=points)
        logger.info("Workspace successfully indexed", chunk_count=len(self.chunks))
        return len(self.chunks)

    def query(self, query_str: str, top_k: int = 5) -> List[Dict[str, Any]]:
        """Executes Reciprocal Rank Fusion of BM25 + Gemini Dense Vector search."""
        if not self.chunks or not self.bm25:
            return []

        # 1. BM25 Sparse Search
        query_tokens = query_str.lower().split()
        bm25_scores = self.bm25.get_scores(query_tokens)
        bm25_ranked_indices = sorted(range(len(bm25_scores)), key=lambda i: bm25_scores[i], reverse=True)[:top_k * 2]

        # 2. Dense Vector Search
        query_vector = self._get_embedding(query_str)
        dense_results = self.qdrant.search(
            collection_name=self.collection_name,
            query_vector=query_vector,
            limit=top_k * 2,
        )

        # 3. Reciprocal Rank Fusion (RRF)
        rrf_scores: Dict[int, float] = {}
        c = 60  # Standard smoothing constant

        for rank, idx in enumerate(bm25_ranked_indices):
            rrf_scores[idx] = rrf_scores.get(idx, 0.0) + (1.0 / (c + rank + 1))

        for rank, hit in enumerate(dense_results):
            idx = int(hit.id)
            rrf_scores[idx] = rrf_scores.get(idx, 0.0) + (1.0 / (c + rank + 1))

        sorted_fused = sorted(rrf_scores.items(), key=lambda item: item[1], reverse=True)[:top_k]

        output: List[Dict[str, Any]] = []
        for idx, score in sorted_fused:
            chunk = self.chunks[idx]
            output.append({
                "chunk_id": chunk.chunk_id,
                "file_path": chunk.file_path,
                "symbol_name": chunk.symbol_name,
                "start_line": chunk.start_line,
                "end_line": chunk.end_line,
                "content": chunk.content,
                "relevance_score": score,
            })

        return output






# Export alias for worker compatibility
HybridSearchEngine = HybridCodeRetriever