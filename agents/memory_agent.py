"""
Memory Agent
Manages long-term memory for the multi-agent system
"""
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from memory.vector_store import VectorStore
from memory.metadata_store import MetadataStore
from typing import List, Dict, Any
from datetime import datetime


class MemoryAgent:
    """
    Agent responsible for managing long-term memory.
    Stores conversations, knowledge, and agent states.
    Provides retrieval via keywords and vector similarity.
    """
    
    def __init__(self):
        self.name = "MemoryAgent"
        self.vector_store = VectorStore()
        self.metadata_store = MetadataStore()
    
    def process(self, task: Dict[str, Any]) -> Dict[str, Any]:
        """
        Process a memory-related task.
        
        Args:
            task: Dictionary with:
                - action: 'store' or 'retrieve'
                - data: Content to store or query parameters
                
        Returns:
            Result dictionary with success status and data
        """
        action = task.get('action')
        
        if action == 'store':
            return self._store_memory(task.get('data', {}))
        elif action == 'retrieve':
            return self._retrieve_memory(task.get('data', {}))
        else:
            return {
                'success': False,
                'agent': self.name,
                'error': f"Unknown action: {action}",
                'confidence': 0.0
            }
    
    def _store_memory(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Store information in memory.
        
        Args:
            data: Dictionary with:
                - content: Text to store
                - type: Entry type (conversation, knowledge, task)
                - agent: Source agent
                - topics: List of topics
                - confidence: Confidence score
                - source: Source of information
        """
        content = data.get('content', '')
        entry_type = data.get('type', 'conversation')
        agent = data.get('agent')
        topics = data.get('topics', [])
        confidence = data.get('confidence')
        source = data.get('source')
        
        # Add to vector store for similarity search
        metadata = {
            'type': entry_type,
            'agent': agent,
            'topics': topics,
            'timestamp': datetime.now().isoformat()
        }
        vector_index = self.vector_store.add(content, metadata)
        
        # Add to metadata store for structured queries
        entry_id = self.metadata_store.add_entry(
            content=content,
            entry_type=entry_type,
            agent=agent,
            confidence=confidence,
            topics=topics,
            source=source
        )
        
        return {
            'success': True,
            'agent': self.name,
            'action': 'stored',
            'entry_id': entry_id,
            'vector_index': vector_index,
            'message': f"Stored {entry_type} in memory",
            'confidence': 1.0
        }
    
    def _retrieve_memory(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Retrieve information from memory.
        
        Args:
            data: Dictionary with:
                - query: Search query (for vector search)
                - topics: Filter by topics
                - agent: Filter by agent
                - type: Filter by entry type
                - limit: Maximum results
                - min_confidence: Minimum confidence threshold
        """
        query = data.get('query', '')
        topics = data.get('topics', [])
        agent_filter = data.get('agent')
        type_filter = data.get('type')
        limit = data.get('limit', 5)
        min_confidence = data.get('min_confidence', 0.0)
        
        results = []
        
        # If we have a query, use vector similarity search
        if query:
            vector_results = self.vector_store.search(
                query=query,
                top_k=limit,
                min_similarity=0.1  # Low threshold to get candidates
            )
            
            # Filter by metadata if needed
            for result in vector_results:
                metadata = result.get('metadata', {})
                
                # Apply filters
                if topics and not any(t in metadata.get('topics', []) for t in topics):
                    continue
                if agent_filter and metadata.get('agent') != agent_filter:
                    continue
                if type_filter and metadata.get('type') != type_filter:
                    continue
                
                results.append({
                    'content': result['text'],
                    'similarity': result['similarity'],
                    'metadata': metadata
                })
        
        # Also get recent conversations from metadata store
        recent = self.metadata_store.get_recent(count=limit, entry_type=type_filter)
        
        # Combine and deduplicate results
        seen_content = set()
        combined_results = []
        
        for result in results:
            if result['content'] not in seen_content:
                seen_content.add(result['content'])
                combined_results.append(result)
        
        for entry in recent:
            if entry['content'] not in seen_content and len(combined_results) < limit:
                seen_content.add(entry['content'])
                combined_results.append({
                    'content': entry['content'],
                    'similarity': 0.0,  # Not from vector search
                    'metadata': {
                        'agent': entry['agent'],
                        'type': entry['type'],
                        'topics': entry['topics'],
                        'timestamp': entry['timestamp'],
                        'confidence': entry['confidence']
                    }
                })
        
        # Calculate confidence based on result quality
        confidence = 0.9 if len(combined_results) > 0 else 0.3
        
        return {
            'success': True,
            'agent': self.name,
            'action': 'retrieved',
            'results': combined_results[:limit],
            'count': len(combined_results[:limit]),
            'message': f"Retrieved {len(combined_results[:limit])} memory entries",
            'confidence': confidence
        }
    
    def get_conversation_history(self, limit: int = 10) -> List[Dict[str, Any]]:
        """Get recent conversation history."""
        return self.metadata_store.get_recent(count=limit, entry_type='conversation')
    
    def clear_memory(self):
        """Clear all memory (for testing)."""
        self.vector_store.clear()
        self.metadata_store.clear()
