"""
Metadata Store Implementation
Manages structured metadata for conversations and knowledge base entries
"""
from typing import List, Dict, Any, Optional
from datetime import datetime
import json


class MetadataStore:
    """
    Store and query metadata for conversation history and knowledge base.
    Supports filtering by agent, time range, topic, and confidence.
    """
    
    def __init__(self):
        self.entries = []
        self.next_id = 1
    
    def add_entry(
        self,
        content: str,
        entry_type: str,
        agent: str = None,
        confidence: float = None,
        topics: List[str] = None,
        source: str = None,
        additional_metadata: Dict[str, Any] = None
    ) -> int:
        """
        Add a metadata entry.
        
        Args:
            content: The main content/text
            entry_type: Type of entry ('conversation', 'knowledge', 'task', etc.)
            agent: Agent that created this entry
            confidence: Confidence score (0-1)
            topics: List of relevant topics/keywords
            source: Source of the information
            additional_metadata: Any additional metadata
            
        Returns:
            Entry ID
        """
        entry = {
            'id': self.next_id,
            'content': content,
            'type': entry_type,
            'agent': agent,
            'confidence': confidence,
            'topics': topics or [],
            'source': source,
            'timestamp': datetime.now().isoformat(),
            'metadata': additional_metadata or {}
        }
        
        self.entries.append(entry)
        self.next_id += 1
        
        return entry['id']
    
    def get_by_id(self, entry_id: int) -> Optional[Dict[str, Any]]:
        """Get an entry by ID."""
        for entry in self.entries:
            if entry['id'] == entry_id:
                return entry
        return None
    
    def query(
        self,
        entry_type: str = None,
        agent: str = None,
        topics: List[str] = None,
        min_confidence: float = None,
        start_time: str = None,
        end_time: str = None,
        limit: int = None
    ) -> List[Dict[str, Any]]:
        """
        Query entries with filters.
        
        Args:
            entry_type: Filter by entry type
            agent: Filter by agent name
            topics: Filter by topics (returns entries with ANY of these topics)
            min_confidence: Minimum confidence score
            start_time: Start timestamp (ISO format)
            end_time: End timestamp (ISO format)
            limit: Maximum number of results
            
        Returns:
            List of matching entries (newest first)
        """
        results = []
        
        for entry in self.entries:
            # Apply filters
            if entry_type and entry['type'] != entry_type:
                continue
            
            if agent and entry['agent'] != agent:
                continue
            
            if topics and not any(topic in entry['topics'] for topic in topics):
                continue
            
            if min_confidence is not None and entry['confidence'] is not None:
                if entry['confidence'] < min_confidence:
                    continue
            
            if start_time and entry['timestamp'] < start_time:
                continue
            
            if end_time and entry['timestamp'] > end_time:
                continue
            
            results.append(entry)
        
        # Sort by timestamp (newest first)
        results.sort(key=lambda x: x['timestamp'], reverse=True)
        
        # Apply limit
        if limit:
            results = results[:limit]
        
        return results
    
    def get_recent(self, count: int = 10, entry_type: str = None) -> List[Dict[str, Any]]:
        """Get the most recent entries."""
        return self.query(entry_type=entry_type, limit=count)
    
    def get_by_agent(self, agent: str, limit: int = None) -> List[Dict[str, Any]]:
        """Get all entries from a specific agent."""
        return self.query(agent=agent, limit=limit)
    
    def get_by_topic(self, topic: str, limit: int = None) -> List[Dict[str, Any]]:
        """Get entries related to a specific topic."""
        return self.query(topics=[topic], limit=limit)
    
    def count(self, entry_type: str = None) -> int:
        """Count entries, optionally filtered by type."""
        if entry_type:
            return len([e for e in self.entries if e['type'] == entry_type])
        return len(self.entries)
    
    def clear(self):
        """Clear all entries."""
        self.entries = []
        self.next_id = 1
    
    def export_to_dict(self) -> Dict[str, Any]:
        """Export store to dictionary."""
        return {
            'entries': self.entries,
            'next_id': self.next_id
        }
    
    def import_from_dict(self, data: Dict[str, Any]):
        """Import store from dictionary."""
        self.entries = data.get('entries', [])
        self.next_id = data.get('next_id', 1)
