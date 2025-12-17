"""
Coordinator Agent
Central orchestrator managing all agent interactions
"""
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from agents.memory_agent import MemoryAgent
from agents.research_agent import ResearchAgent
from agents.analysis_agent import AnalysisAgent
from typing import Dict, Any, List
from datetime import datetime
import re


class CoordinatorAgent:
    """
    Central coordinator managing all agent interactions.
    Responsible for:
    - Query complexity analysis
    - Task decomposition
    - Agent selection and routing
    - Response merging
    - Error handling
    """
    
    def __init__(self):
        self.name = "Coordinator"
        self.memory_agent = MemoryAgent()
        self.research_agent = ResearchAgent()
        self.analysis_agent = AnalysisAgent()
        self.trace = []
    
    def process_query(self, query: str) -> Dict[str, Any]:
        """
        Process a user query through the multi-agent system.
        
        Args:
            query: User's question or request
            
        Returns:
            Dictionary with:
                - response: Final answer
                - trace: Detailed agent collaboration trace
                - confidence: Overall confidence score
        """
        self.trace = []
        self._log_trace("COORDINATOR", f"Received query: {query}")
        
        try:
            # Step 1: Analyze query complexity
            complexity = self._analyze_complexity(query)
            self._log_trace("COORDINATOR", f"Query complexity: {complexity['level']} (score: {complexity['score']:.2f})")
            
            # Step 2: Check memory for similar past queries
            memory_check = self._check_memory(query)
            self._log_trace("COORDINATOR", f"Memory check: {memory_check['message']}")
            
            # Step 3: Decompose task and plan execution
            plan = self._create_execution_plan(query, complexity, memory_check)
            self._log_trace("COORDINATOR", f"Execution plan: {len(plan['steps'])} steps planned")
            for i, step in enumerate(plan['steps'], 1):
                self._log_trace("COORDINATOR", f"  Step {i}: {step['agent']} - {step['action']}")
            
            # Step 4: Execute plan
            results = self._execute_plan(plan, query)
            
            # Step 5: Merge results and generate response
            final_response = self._merge_results(results, query)
            self._log_trace("COORDINATOR", f"Final response generated (confidence: {final_response['confidence']:.2f})")
            
            # Step 6: Store in memory for future reference
            self._store_conversation(query, final_response)
            
            return {
                'success': True,
                'response': final_response['text'],
                'confidence': final_response['confidence'],
                'trace': self.trace,
                'agents_used': list(set([step['agent'] for step in plan['steps']]))
            }
            
        except Exception as e:
            self._log_trace("COORDINATOR", f"ERROR: {str(e)}", level="ERROR")
            return self._handle_error(query, str(e))
    
    def _analyze_complexity(self, query: str) -> Dict[str, Any]:
        """Analyze query complexity to determine required agents."""
        score = 0.0
        indicators = []
        
        query_lower = query.lower()
        
        # Check for comparison keywords
        comparison_words = ['compare', 'versus', 'vs', 'difference', 'better', 'best']
        if any(word in query_lower for word in comparison_words):
            score += 0.3
            indicators.append('comparison')
        
        # Check for analysis keywords
        analysis_words = ['analyze', 'evaluate', 'assess', 'recommend', 'suggest', 'which']
        if any(word in query_lower for word in analysis_words):
            score += 0.3
            indicators.append('analysis')
        
        # Check for memory/recall keywords
        memory_words = ['previous', 'earlier', 'before', 'last time', 'remember', 'recall']
        if any(word in query_lower for word in memory_words):
            score += 0.2
            indicators.append('memory_recall')
        
        # Check for multi-topic queries (multiple 'and' or commas)
        if query.count('and') > 1 or query.count(',') > 1:
            score += 0.2
            indicators.append('multi_topic')
        
        # Determine complexity level
        if score >= 0.5:
            level = 'complex'
        elif score >= 0.2:
            level = 'moderate'
        else:
            level = 'simple'
        
        return {
            'level': level,
            'score': score,
            'indicators': indicators
        }
    
    def _check_memory(self, query: str) -> Dict[str, Any]:
        """Check if similar queries exist in memory."""
        memory_result = self.memory_agent.process({
            'action': 'retrieve',
            'data': {
                'query': query,
                'limit': 3,
                'type': 'conversation'
            }
        })
        
        if memory_result['success'] and memory_result['count'] > 0:
            self._log_trace("MEMORY_AGENT", f"Found {memory_result['count']} related past conversations")
            for i, result in enumerate(memory_result['results'][:2], 1):
                self._log_trace("MEMORY_AGENT", f"  Past query {i}: {result['content'][:80]}... (similarity: {result['similarity']:.2f})")
        
        return memory_result
    
    def _create_execution_plan(self, query: str, complexity: Dict[str, Any], memory_check: Dict[str, Any]) -> Dict[str, Any]:
        """Create an execution plan based on query analysis."""
        steps = []
        
        # If memory recall is explicitly requested
        if 'memory_recall' in complexity['indicators']:
            steps.append({
                'agent': 'MemoryAgent',
                'action': 'retrieve',
                'params': {'query': query, 'limit': 5}
            })
            return {'steps': steps, 'strategy': 'memory_only'}
        
        # For simple queries: just research
        if complexity['level'] == 'simple':
            steps.append({
                'agent': 'ResearchAgent',
                'action': 'research',
                'params': {'query': query}
            })
            steps.append({
                'agent': 'MemoryAgent',
                'action': 'store',
                'params': {'type': 'knowledge'}
            })
            return {'steps': steps, 'strategy': 'simple_lookup'}
        
        # For moderate queries: research + analysis
        elif complexity['level'] == 'moderate':
            steps.append({
                'agent': 'ResearchAgent',
                'action': 'research',
                'params': {'query': query}
            })
            
            if 'analysis' in complexity['indicators']:
                steps.append({
                    'agent': 'AnalysisAgent',
                    'action': 'summarize',
                    'params': {}
                })
            
            steps.append({
                'agent': 'MemoryAgent',
                'action': 'store',
                'params': {'type': 'knowledge'}
            })
            
            return {'steps': steps, 'strategy': 'research_and_analyze'}
        
        # For complex queries: full pipeline
        else:
            steps.append({
                'agent': 'ResearchAgent',
                'action': 'research',
                'params': {'query': query}
            })
            
            if 'comparison' in complexity['indicators']:
                steps.append({
                    'agent': 'AnalysisAgent',
                    'action': 'compare',
                    'params': {}
                })
            
            if 'analysis' in complexity['indicators'] or any(word in query.lower() for word in ['recommend', 'best', 'suggest']):
                steps.append({
                    'agent': 'AnalysisAgent',
                    'action': 'recommend',
                    'params': {}
                })
            
            steps.append({
                'agent': 'MemoryAgent',
                'action': 'store',
                'params': {'type': 'knowledge'}
            })
            
            return {'steps': steps, 'strategy': 'full_analysis'}
    
    def _execute_plan(self, plan: Dict[str, Any], query: str) -> List[Dict[str, Any]]:
        """Execute the planned steps sequentially."""
        results = []
        previous_result = None
        
        for step in plan['steps']:
            agent_name = step['agent']
            action = step['action']
            params = step['params']
            
            self._log_trace(agent_name, f"Executing action: {action}")
            
            try:
                if agent_name == 'ResearchAgent':
                    result = self.research_agent.process({
                        'query': query,
                        **params
                    })
                    
                elif agent_name == 'AnalysisAgent':
                    # Analysis agent consumes previous research results
                    data = previous_result if previous_result else {}
                    result = self.analysis_agent.process({
                        'type': action,
                        'data': data,
                        'query': query,
                        **params
                    })
                    
                elif agent_name == 'MemoryAgent':
                    if action == 'store':
                        # Store the latest result
                        content_to_store = query
                        if previous_result and previous_result.get('success'):
                            content_to_store = f"Q: {query}\nA: {str(previous_result.get('message', ''))}"
                        
                        result = self.memory_agent.process({
                            'action': 'store',
                            'data': {
                                'content': content_to_store,
                                'type': params.get('type', 'conversation'),
                                'agent': 'Coordinator',
                                'topics': self._extract_topics(query),
                                'confidence': previous_result.get('confidence', 0.5) if previous_result else 0.5
                            }
                        })
                    else:
                        result = self.memory_agent.process({
                            'action': action,
                            'data': params
                        })
                
                else:
                    result = {'success': False, 'message': f'Unknown agent: {agent_name}'}
                
                # Log result
                if result.get('success'):
                    self._log_trace(agent_name, f"✓ {result.get('message', 'Success')} (confidence: {result.get('confidence', 0):.2f})")
                else:
                    self._log_trace(agent_name, f"✗ {result.get('message', 'Failed')}", level="WARNING")
                
                results.append(result)
                previous_result = result
                
            except Exception as e:
                error_result = {
                    'success': False,
                    'agent': agent_name,
                    'error': str(e),
                    'confidence': 0.0
                }
                self._log_trace(agent_name, f"ERROR: {str(e)}", level="ERROR")
                results.append(error_result)
        
        return results
    
    def _merge_results(self, results: List[Dict[str, Any]], query: str) -> Dict[str, Any]:
        """Merge results from multiple agents into final response."""
        # Filter successful results
        successful = [r for r in results if r.get('success')]
        
        if not successful:
            return {
                'text': "I apologize, but I wasn't able to find information to answer your question.",
                'confidence': 0.1
            }
        
        # Build response text
        response_parts = []
        
        # Extract research findings
        research_results = [r for r in successful if r.get('agent') == 'ResearchAgent']
        if research_results:
            research = research_results[0]
            findings = research.get('findings', [])
            
            # Check if this is a Groq AI response
            if len(findings) == 1 and findings[0].get('topic') == 'groq_research':
                # Groq AI response - display directly without extra formatting
                response_parts.append(findings[0]['summary'])
            elif len(findings) == 1:
                # Single finding from knowledge base - show full details
                finding = findings[0]
                response_parts.append(finding['summary'])
                
                # Add details if available
                details = finding.get('data', {}).get('details', {})
                if details:
                    response_parts.append("\n**Key Details:**")
                    for key, value in list(details.items())[:5]:
                        if isinstance(value, list):
                            response_parts.append(f"- **{key.replace('_', ' ').title()}**: {', '.join(str(v) for v in value[:3])}")
                        else:
                            response_parts.append(f"- **{key.replace('_', ' ').title()}**: {value}")
            elif len(findings) > 1:
                # Multiple findings - show summaries
                for finding in findings:
                    topic = finding.get('topic', 'Unknown').replace('_', ' ').title()
                    # Skip 'groq_research' topic title, just show content
                    if finding.get('topic') != 'groq_research':
                        response_parts.append(f"\n**{topic}:**")
                    response_parts.append(finding['summary'])
        
        # Extract analysis results
        analysis_results = [r for r in successful if r.get('agent') == 'AnalysisAgent']
        if analysis_results:
            for analysis in analysis_results:
                analysis_type = analysis.get('analysis_type')
                
                if analysis_type == 'comparison':
                    response_parts.append(f"\n{analysis.get('summary', '')}")
                
                elif analysis_type == 'recommendation':
                    response_parts.append(f"\n{analysis.get('recommendation_text', '')}")
                
                elif analysis_type == 'summarization':
                    response_parts.append(f"\n{analysis.get('overall_summary', '')}")
        
        # Extract memory results
        memory_results = [r for r in successful if r.get('agent') == 'MemoryAgent' and r.get('action') == 'retrieved']
        if memory_results and memory_results[0].get('count', 0) > 0:
            memory = memory_results[0]
            response_parts.append("\n**Related Past Conversations:**")
            for result in memory.get('results', [])[:2]:
                response_parts.append(f"- {result['content'][:100]}...")
        
        # Calculate overall confidence
        confidences = [r.get('confidence', 0.5) for r in successful if r.get('confidence') is not None]
        overall_confidence = sum(confidences) / len(confidences) if confidences else 0.5
        
        response_text = '\n'.join(response_parts) if response_parts else "I found some information but couldn't format a complete answer."
        
        return {
            'text': response_text,
            'confidence': overall_confidence
        }
    
    def _store_conversation(self, query: str, response: Dict[str, Any]):
        """Store the conversation in memory."""
        self.memory_agent.process({
            'action': 'store',
            'data': {
                'content': f"Query: {query}\nResponse: {response['text'][:200]}...",
                'type': 'conversation',
                'agent': 'Coordinator',
                'topics': self._extract_topics(query),
                'confidence': response['confidence']
            }
        })
        self._log_trace("COORDINATOR", "Conversation stored in memory")
    
    def _extract_topics(self, text: str) -> List[str]:
        """Extract topics/keywords from text."""
        words = re.findall(r'\w+', text.lower())
        stop_words = {'what', 'is', 'the', 'a', 'an', 'how', 'why', 'when', 'where', 'which', 
                     'who', 'for', 'and', 'or', 'but', 'in', 'on', 'at', 'to', 'from', 'about', 'can', 'you'}
        topics = [w for w in words if w not in stop_words and len(w) > 3]
        return topics[:5]  # Top 5 topics
    
    def _log_trace(self, agent: str, message: str, level: str = "INFO"):
        """Add an entry to the trace log."""
        self.trace.append({
            'timestamp': datetime.now().isoformat(),
            'agent': agent,
            'message': message,
            'level': level
        })
    
    def _handle_error(self, query: str, error: str) -> Dict[str, Any]:
        """Handle errors gracefully with fallback response."""
        return {
            'success': False,
            'response': f"I encountered an error while processing your query: {error}",
            'confidence': 0.0,
            'trace': self.trace,
            'agents_used': []
        }
    
    def get_trace_text(self) -> str:
        """Get formatted trace as text."""
        lines = []
        for entry in self.trace:
            timestamp = entry['timestamp'].split('T')[1][:8]
            lines.append(f"[{timestamp}] {entry['agent']}: {entry['message']}")
        return '\n'.join(lines)
