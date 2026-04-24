"""
JARVIS RAG Memory System
Connects to ChromaDB + unified search platform for persistent memory.
Semantic recall, conversation history, and knowledge retrieval.
"""
import asyncio
import json
import os
from datetime import datetime
from typing import Dict, List, Optional, Any
from dataclasses import dataclass
from pathlib import Path


@dataclass
class MemoryDocument:
    id: str
    content: str
    metadata: Dict[str, Any]
    embedding: Optional[List[float]] = None
    created_at: str = ""

    def __post_init__(self):
        if not self.created_at:
            self.created_at = datetime.now().isoformat()


class RAGMemory:
    """
    RAG-based memory system using ChromaDB.
    Provides: semantic search, conversation recall, knowledge injection.
    """

    def __init__(self, config: dict = None):
        self.config = config or {}
        self.collection_name = self.config.get("collection", "jarvis_memory")
        self.embedding_model = self.config.get("embedding_model", "all-MiniLM-L6-v2")
        self.data_dir = Path(r"C:\Users\karma\jarvis\memory")
        self.data_dir.mkdir(parents=True, exist_ok=True)
        self.db = None
        self.is_initialized = False

    async def initialize(self):
        """Initialize ChromaDB."""
        try:
            import chromadb
            client = chromadb.PersistentClient(path=str(self.data_dir / "chroma"))
            self.db = client.get_or_create_collection(
                name=self.collection_name,
                metadata={"hnsw:space": "cosine"}
            )
            self.is_initialized = True
            print(f"[RAG] ChromaDB initialized: {self.db.count()} documents")
        except ImportError:
            print("[RAG] Install: pip install chromadb sentence-transformers")
            self._use_fallback()
        except Exception as e:
            print(f"[RAG] Error: {e}")
            self._use_fallback()

    def _use_fallback(self):
        """Use JSON file as fallback."""
        self.is_initialized = True
        self.memory_file = self.data_dir / "rag_memory.json"
        if self.memory_file.exists():
            with open(self.memory_file, "r") as f:
                self.documents = json.load(f)
        else:
            self.documents = []

    async def store(self, content: str, metadata: dict = None) -> str:
        """Store a memory document."""
        doc_id = f"mem_{datetime.now().strftime('%Y%m%d%H%M%S')}_{hash(content) % 10000}"
        metadata = metadata or {}
        metadata["created_at"] = datetime.now().isoformat()

        if self.db:
            # Generate embedding
            embedding = self._generate_embedding(content)

            self.db.add(
                documents=[content],
                metadatas=[metadata],
                ids=[doc_id],
                embeddings=[embedding]
            )
        else:
            # Fallback: JSON storage
            doc = MemoryDocument(id=doc_id, content=content, metadata=metadata)
            self.documents.append({"id": doc_id, "content": content, "metadata": metadata})
            self._save_fallback()

        return doc_id

    async def search(self, query: str, n_results: int = 5) -> List[dict]:
        """Semantic search in memory."""
        if self.db:
            query_embedding = self._generate_embedding(query)
            results = self.db.query(
                query_embeddings=[query_embedding],
                n_results=n_results,
                include=["documents", "metadatas", "distances"]
            )
            return [
                {
                    "content": doc,
                    "metadata": meta,
                    "distance": dist
                }
                for doc, meta, dist in zip(
                    results["documents"][0],
                    results["metadatas"][0],
                    results["distances"][0]
                )
            ]
        else:
            # Fallback: simple text search
            results = []
            query_lower = query.lower()
            for doc in self.documents:
                score = self._simple_score(query_lower, doc["content"].lower())
                if score > 0:
                    results.append({**doc, "distance": 1.0 - score})
            results.sort(key=lambda x: x["distance"])
            return results[:n_results]

    def _generate_embedding(self, text: str) -> List[float]:
        """Generate embedding using sentence-transformers."""
        try:
            from sentence_transformers import SentenceTransformer
            model = SentenceTransformer(self.embedding_model)
            return model.encode(text).tolist()
        except ImportError:
            # Simple TF-IDF fallback
            words = text.lower().split()
            return [hash(w) % 1000 / 1000.0 for w in words[:384]]

    def _simple_score(self, query: str, text: str) -> float:
        """Simple keyword matching score."""
        query_words = set(query.split())
        text_words = set(text.split())
        if not query_words:
            return 0
        overlap = len(query_words & text_words) / len(query_words)
        return overlap

    def _save_fallback(self):
        """Save to JSON file."""
        with open(self.memory_file, "w") as f:
            json.dump(self.documents, f, indent=2)

    async def store_conversation(self, role: str, content: str, context: dict = None):
        """Store a conversation turn."""
        metadata = {
            "type": "conversation",
            "role": role,
            **(context or {})
        }
        await self.store(content, metadata)

    async def store_insight(self, insight: str, category: str = "general", importance: float = 0.5):
        """Store an insight or learned fact."""
        metadata = {
            "type": "insight",
            "category": category,
            "importance": importance
        }
        await self.store(insight, metadata)

    async def get_conversation_history(self, limit: int = 20) -> List[dict]:
        """Get recent conversation history."""
        if self.db:
            results = self.db.get(
                where={"type": "conversation"},
                limit=limit,
                include=["documents", "metadatas"]
            )
            return [
                {"role": meta.get("role", "unknown"), "content": doc}
                for doc, meta in zip(results["documents"], results["metadatas"])
            ]
        else:
            convos = [d for d in self.documents if d.get("metadata", {}).get("type") == "conversation"]
            return [{"role": d["metadata"].get("role"), "content": d["content"]} for d in convos[-limit:]]

    async def get_insights(self, category: str = None, limit: int = 10) -> List[dict]:
        """Get stored insights."""
        if self.db:
            where_clause = {"type": "insight"}
            if category:
                where_clause["category"] = category
            results = self.db.get(where=where_clause, limit=limit, include=["documents", "metadatas"])
            return [
                {"content": doc, "category": meta.get("category"), "importance": meta.get("importance")}
                for doc, meta in zip(results["documents"], results["metadatas"])
            ]
        else:
            insights = [d for d in self.documents if d.get("metadata", {}).get("type") == "insight"]
            if category:
                insights = [d for d in insights if d.get("metadata", {}).get("category") == category]
            return [{"content": d["content"], **d["metadata"]} for d in insights[-limit:]]

    async def inject_context(self, query: str) -> str:
        """Retrieve relevant context for a query."""
        memories = await self.search(query, n_results=5)
        if not memories:
            return ""

        context_parts = []
        for mem in memories:
            content = mem.get("content", "")[:200]
            mem_type = mem.get("metadata", {}).get("type", "unknown")
            context_parts.append(f"[{mem_type}] {content}")

        return "\n\n".join(context_parts)

    async def count(self) -> int:
        """Count stored documents."""
        if self.db:
            return self.db.count()
        return len(self.documents)

    async def clear(self):
        """Clear all memories."""
        if self.db:
            ids = self.db.get()["ids"]
            if ids:
                self.db.delete(ids=ids)
        else:
            self.documents = []
            self._save_fallback()

    async def export(self, path: str = None):
        """Export all memories."""
        path = path or str(self.data_dir / "memory_export.json")
        if self.db:
            data = self.db.get(include=["documents", "metadatas"])
            export_data = [
                {"id": id, "content": doc, "metadata": meta}
                for id, doc, meta in zip(data["ids"], data["documents"], data["metadatas"])
            ]
        else:
            export_data = self.documents

        with open(path, "w") as f:
            json.dump(export_data, f, indent=2)
        return path


async def main():
    """Test RAG memory."""
    memory = RAGMemory()
    await memory.initialize()

    # Store some memories
    await memory.store("The user prefers Python for backend development")
    await memory.store("Project deadline is April 15, 2026")
    await memory.store_insight("User works best with async/await patterns", category="coding", importance=0.8)

    # Search
    results = await memory.search("Python development")
    print(f"Found {len(results)} memories:")
    for r in results:
        print(f"  - {r['content'][:80]}")

    # Get context
    context = await memory.inject_context("What programming language does the user prefer?")
    print(f"\nContext:\n{context}")

    print(f"\nTotal memories: {await memory.count()}")


if __name__ == "__main__":
    asyncio.run(main())
