"""
Vector Store Implementation
Provides vector similarity search using TF-IDF vectorization
"""
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
import numpy as np
from typing import List, Dict, Tuple, Any
import json
from datetime import datetime


class VectorStore:
    """
    Vector store for semantic similarity search.
    Uses TF-IDF vectorization and cosine similarity.
    """
    
    def __init__(self):
        self.vectorizer = TfidfVectorizer(
            max_features=1000,
            stop_words='english',
            ngram_range=(1, 2)
        )
        self.documents = []
        self.metadata = []
        self.vectors = None
        self.is_fitted = False
    
    def add(self, text: str, metadata: Dict[str, Any] = None) -> int:
        """
        Add a document to the vector store.
        
        Args:
            text: The text content to store
            metadata: Optional metadata dictionary
            
        Returns:
            Index of the added document
        """
        self.documents.append(text)
        self.metadata.append(metadata or {})
        
        # Refit the vectorizer with all documents
        if len(self.documents) > 0:
            self.vectors = self.vectorizer.fit_transform(self.documents)
            self.is_fitted = True
        
        return len(self.documents) - 1
    
    def search(self, query: str, top_k: int = 5, min_similarity: float = 0.0) -> List[Dict[str, Any]]:
        """
        Search for similar documents using vector similarity.
        
        Args:
            query: The search query
            top_k: Number of results to return
            min_similarity: Minimum similarity threshold (0-1)
            
        Returns:
            List of dictionaries containing:
                - text: The document text
                - metadata: Associated metadata
                - similarity: Similarity score (0-1)
                - index: Document index
        """
        if not self.is_fitted or len(self.documents) == 0:
            return []
        
        # Vectorize the query
        query_vector = self.vectorizer.transform([query])
        
        # Calculate similarities
        similarities = cosine_similarity(query_vector, self.vectors)[0]
        
        # Get top k results above threshold
        top_indices = np.argsort(similarities)[::-1]
        
        results = []
        for idx in top_indices:
            similarity = float(similarities[idx])
            if similarity >= min_similarity and len(results) < top_k:
                results.append({
                    'text': self.documents[idx],
                    'metadata': self.metadata[idx],
                    'similarity': similarity,
                    'index': int(idx)
                })
        
        return results
    
    def get_by_index(self, index: int) -> Dict[str, Any]:
        """Get a specific document by index."""
        if 0 <= index < len(self.documents):
            return {
                'text': self.documents[index],
                'metadata': self.metadata[index],
                'index': index
            }
        return None
    
    def clear(self):
        """Clear all documents from the store."""
        self.documents = []
        self.metadata = []
        self.vectors = None
        self.is_fitted = False
    
    def size(self) -> int:
        """Get the number of documents in the store."""
        return len(self.documents)
    
    def export_to_dict(self) -> Dict[str, Any]:
        """Export the store to a dictionary (for persistence)."""
        return {
            'documents': self.documents,
            'metadata': self.metadata,
            'size': len(self.documents)
        }
    
    def import_from_dict(self, data: Dict[str, Any]):
        """Import the store from a dictionary."""
        self.documents = data.get('documents', [])
        self.metadata = data.get('metadata', [])
        
        if len(self.documents) > 0:
            self.vectors = self.vectorizer.fit_transform(self.documents)
            self.is_fitted = True
