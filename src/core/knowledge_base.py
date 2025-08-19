import json
import sqlite3
import numpy as np
from typing import List, Dict, Optional, Any, Tuple
from pathlib import Path
import logging
from datetime import datetime
import pickle
import hashlib

# Conditional imports for optional dependencies
try:
    import chromadb
    from chromadb.config import Settings as ChromaSettings
    CHROMADB_AVAILABLE = True
except ImportError:
    CHROMADB_AVAILABLE = False
    chromadb = None

try:
    from sentence_transformers import SentenceTransformer
    SENTENCE_TRANSFORMERS_AVAILABLE = True
except ImportError:
    SENTENCE_TRANSFORMERS_AVAILABLE = False
    SentenceTransformer = None

from config.settings import settings

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class VectorKnowledgeBase:
    """Vector-based knowledge base for semantic search and retrieval"""
    
    def __init__(self):
        self.embedding_model = None
        self.chroma_client = None
        self.collection = None
        self.fallback_db_path = settings.KNOWLEDGE_DIR / "fallback_knowledge.db"
        self.init_systems()
    
    def init_systems(self):
        """Initialize embedding model and vector database"""
        # Initialize embedding model
        if SENTENCE_TRANSFORMERS_AVAILABLE:
            try:
                logger.info(f"Loading embedding model: {settings.EMBEDDING_MODEL}")
                self.embedding_model = SentenceTransformer(settings.EMBEDDING_MODEL)
                logger.info("Embedding model loaded successfully")
            except Exception as e:
                logger.error(f"Failed to load embedding model: {e}")
                self.embedding_model = None
        else:
            logger.warning("sentence-transformers not available. Install with: pip install sentence-transformers")
        
        # Initialize ChromaDB
        if CHROMADB_AVAILABLE:
            try:
                self.chroma_client = chromadb.PersistentClient(
                    path=str(settings.VECTOR_DB_PATH),
                    settings=ChromaSettings(anonymized_telemetry=False)
                )
                self.collection = self.chroma_client.get_or_create_collection(
                    name="knowledge_base",
                    metadata={"description": "Local AI knowledge base"}
                )
                logger.info("ChromaDB initialized successfully")
            except Exception as e:
                logger.error(f"Failed to initialize ChromaDB: {e}")
                self.chroma_client = None
        else:
            logger.warning("chromadb not available. Install with: pip install chromadb")
        
        # Initialize fallback SQLite database
        self.init_fallback_db()
    
    def init_fallback_db(self):
        """Initialize fallback SQLite database"""
        with sqlite3.connect(self.fallback_db_path) as conn:
            cursor = conn.cursor()
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS knowledge_items (
                    id TEXT PRIMARY KEY,
                    title TEXT NOT NULL,
                    content TEXT NOT NULL,
                    category TEXT,
                    source_url TEXT,
                    timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
                    importance_score INTEGER DEFAULT 1,
                    embedding_hash TEXT,
                    metadata TEXT
                )
            """)
            conn.commit()
    
    def add_knowledge(self, title: str, content: str, category: str = None,
                     source_url: str = None, importance_score: int = 1,
                     metadata: Dict = None) -> str:
        """Add knowledge to the vector database"""
        # Generate unique ID
        knowledge_id = hashlib.md5(f"{title}:{content}".encode()).hexdigest()
        
        # Prepare full text for embedding
        full_text = f"{title}\n\n{content}"
        
        success = False
        
        # Try to add to ChromaDB first
        if self.chroma_client and self.embedding_model:
            try:
                # Generate embedding
                embedding = self.embedding_model.encode([full_text])
                
                # Prepare metadata
                doc_metadata = {
                    "title": title,
                    "category": category or "general",
                    "source_url": source_url or "",
                    "importance_score": importance_score,
                    "timestamp": datetime.now().isoformat()
                }
                if metadata:
                    doc_metadata.update(metadata)
                
                # Add to ChromaDB
                self.collection.add(
                    embeddings=embedding.tolist(),
                    documents=[full_text],
                    metadatas=[doc_metadata],
                    ids=[knowledge_id]
                )
                
                logger.info(f"Added knowledge to ChromaDB: {title}")
                success = True
                
            except Exception as e:
                logger.error(f"Failed to add to ChromaDB: {e}")
        
        # Add to fallback database
        try:
            with sqlite3.connect(self.fallback_db_path) as conn:
                cursor = conn.cursor()
                cursor.execute("""
                    INSERT OR REPLACE INTO knowledge_items 
                    (id, title, content, category, source_url, importance_score, metadata)
                    VALUES (?, ?, ?, ?, ?, ?, ?)
                """, (knowledge_id, title, content, category, source_url, 
                      importance_score, json.dumps(metadata) if metadata else None))
                conn.commit()
                
                if not success:
                    logger.info(f"Added knowledge to fallback DB: {title}")
                success = True
                
        except Exception as e:
            logger.error(f"Failed to add to fallback database: {e}")
        
        return knowledge_id if success else None
    
    def search_knowledge(self, query: str, limit: int = 5, 
                        category: str = None, min_score: float = 0.0) -> List[Dict]:
        """Search for relevant knowledge"""
        results = []
        
        # Try ChromaDB first
        if self.chroma_client and self.embedding_model:
            try:
                # Generate query embedding
                query_embedding = self.embedding_model.encode([query])
                
                # Prepare where clause for category filtering
                where_clause = {}
                if category:
                    where_clause["category"] = category
                
                # Search ChromaDB
                chroma_results = self.collection.query(
                    query_embeddings=query_embedding.tolist(),
                    n_results=limit,
                    where=where_clause if where_clause else None
                )
                
                # Process results
                if chroma_results["documents"] and chroma_results["documents"][0]:
                    for i, doc in enumerate(chroma_results["documents"][0]):
                        metadata = chroma_results["metadatas"][0][i]
                        distance = chroma_results["distances"][0][i] if chroma_results["distances"] else 1.0
                        similarity = 1.0 - distance  # Convert distance to similarity
                        
                        if similarity >= min_score:
                            results.append({
                                "id": chroma_results["ids"][0][i],
                                "title": metadata.get("title", ""),
                                "content": doc,
                                "category": metadata.get("category", "general"),
                                "source_url": metadata.get("source_url", ""),
                                "importance_score": metadata.get("importance_score", 1),
                                "similarity_score": similarity,
                                "timestamp": metadata.get("timestamp", "")
                            })
                
                logger.info(f"ChromaDB search returned {len(results)} results")
                
            except Exception as e:
                logger.error(f"ChromaDB search failed: {e}")
        
        # Fallback to keyword search if no vector results
        if not results:
            results = self.fallback_search(query, limit, category)
        
        # Sort by importance and similarity
        results.sort(key=lambda x: (x.get("similarity_score", 0), x.get("importance_score", 0)), reverse=True)
        
        return results[:limit]
    
    def fallback_search(self, query: str, limit: int = 5, category: str = None) -> List[Dict]:
        """Fallback keyword-based search"""
        results = []
        query_words = query.lower().split()
        
        try:
            with sqlite3.connect(self.fallback_db_path) as conn:
                cursor = conn.cursor()
                
                # Build search query
                search_query = """
                    SELECT * FROM knowledge_items 
                    WHERE (LOWER(title) LIKE ? OR LOWER(content) LIKE ?)
                """
                params = [f"%{' '.join(query_words)}%", f"%{' '.join(query_words)}%"]
                
                if category:
                    search_query += " AND category = ?"
                    params.append(category)
                
                search_query += " ORDER BY importance_score DESC LIMIT ?"
                params.append(limit)
                
                cursor.execute(search_query, params)
                columns = [desc[0] for desc in cursor.description]
                rows = cursor.fetchall()
                
                for row in rows:
                    item = dict(zip(columns, row))
                    # Calculate simple similarity score based on keyword matches
                    content_lower = item["content"].lower()
                    title_lower = item["title"].lower()
                    matches = sum(1 for word in query_words if word in content_lower or word in title_lower)
                    similarity = matches / len(query_words) if query_words else 0
                    
                    item["similarity_score"] = similarity
                    results.append(item)
                
                logger.info(f"Fallback search returned {len(results)} results")
                
        except Exception as e:
            logger.error(f"Fallback search failed: {e}")
        
        return results
    
    def get_knowledge_by_id(self, knowledge_id: str) -> Optional[Dict]:
        """Get specific knowledge item by ID"""
        # Try ChromaDB first
        if self.chroma_client:
            try:
                result = self.collection.get(ids=[knowledge_id])
                if result["documents"]:
                    metadata = result["metadatas"][0]
                    return {
                        "id": knowledge_id,
                        "title": metadata.get("title", ""),
                        "content": result["documents"][0],
                        "category": metadata.get("category", "general"),
                        "source_url": metadata.get("source_url", ""),
                        "importance_score": metadata.get("importance_score", 1),
                        "timestamp": metadata.get("timestamp", "")
                    }
            except Exception as e:
                logger.error(f"Failed to get from ChromaDB: {e}")
        
        # Fallback to SQLite
        try:
            with sqlite3.connect(self.fallback_db_path) as conn:
                cursor = conn.cursor()
                cursor.execute("SELECT * FROM knowledge_items WHERE id = ?", (knowledge_id,))
                row = cursor.fetchone()
                if row:
                    columns = [desc[0] for desc in cursor.description]
                    return dict(zip(columns, row))
        except Exception as e:
            logger.error(f"Failed to get from fallback DB: {e}")
        
        return None
    
    def update_knowledge(self, knowledge_id: str, title: str = None, content: str = None,
                        category: str = None, importance_score: int = None) -> bool:
        """Update existing knowledge"""
        # Get current item
        current = self.get_knowledge_by_id(knowledge_id)
        if not current:
            return False
        
        # Update fields
        updated_title = title or current["title"]
        updated_content = content or current["content"]
        updated_category = category or current.get("category", "general")
        updated_importance = importance_score or current.get("importance_score", 1)
        
        # Remove old entry and add updated one
        self.delete_knowledge(knowledge_id)
        new_id = self.add_knowledge(
            title=updated_title,
            content=updated_content,
            category=updated_category,
            source_url=current.get("source_url"),
            importance_score=updated_importance
        )
        
        return new_id is not None
    
    def delete_knowledge(self, knowledge_id: str) -> bool:
        """Delete knowledge from the database"""
        success = False
        
        # Delete from ChromaDB
        if self.chroma_client:
            try:
                self.collection.delete(ids=[knowledge_id])
                success = True
                logger.info(f"Deleted from ChromaDB: {knowledge_id}")
            except Exception as e:
                logger.error(f"Failed to delete from ChromaDB: {e}")
        
        # Delete from fallback DB
        try:
            with sqlite3.connect(self.fallback_db_path) as conn:
                cursor = conn.cursor()
                cursor.execute("DELETE FROM knowledge_items WHERE id = ?", (knowledge_id,))
                conn.commit()
                success = True
                logger.info(f"Deleted from fallback DB: {knowledge_id}")
        except Exception as e:
            logger.error(f"Failed to delete from fallback DB: {e}")
        
        return success
    
    def get_categories(self) -> List[str]:
        """Get all available categories"""
        categories = set()
        
        # Get from ChromaDB
        if self.chroma_client:
            try:
                result = self.collection.get()
                for metadata in result["metadatas"]:
                    categories.add(metadata.get("category", "general"))
            except Exception as e:
                logger.error(f"Failed to get categories from ChromaDB: {e}")
        
        # Get from fallback DB
        try:
            with sqlite3.connect(self.fallback_db_path) as conn:
                cursor = conn.cursor()
                cursor.execute("SELECT DISTINCT category FROM knowledge_items")
                for row in cursor.fetchall():
                    if row[0]:
                        categories.add(row[0])
        except Exception as e:
            logger.error(f"Failed to get categories from fallback DB: {e}")
        
        return sorted(list(categories))
    
    def get_stats(self) -> Dict[str, Any]:
        """Get knowledge base statistics"""
        stats = {
            "total_items": 0,
            "categories": [],
            "vector_db_available": self.chroma_client is not None,
            "embedding_model_available": self.embedding_model is not None
        }
        
        # Get total count
        try:
            with sqlite3.connect(self.fallback_db_path) as conn:
                cursor = conn.cursor()
                cursor.execute("SELECT COUNT(*) FROM knowledge_items")
                stats["total_items"] = cursor.fetchone()[0]
        except Exception as e:
            logger.error(f"Failed to get stats: {e}")
        
        # Get categories
        stats["categories"] = self.get_categories()
        
        return stats
    
    def bulk_import(self, knowledge_items: List[Dict]) -> int:
        """Bulk import knowledge items"""
        imported_count = 0
        
        for item in knowledge_items:
            try:
                knowledge_id = self.add_knowledge(
                    title=item.get("title", ""),
                    content=item.get("content", ""),
                    category=item.get("category"),
                    source_url=item.get("source_url"),
                    importance_score=item.get("importance_score", 1),
                    metadata=item.get("metadata")
                )
                if knowledge_id:
                    imported_count += 1
            except Exception as e:
                logger.error(f"Failed to import item: {e}")
        
        logger.info(f"Bulk imported {imported_count} knowledge items")
        return imported_count

# Global knowledge base instance
knowledge_base = VectorKnowledgeBase()
