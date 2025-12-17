"""
Analysis Agent
Performs reasoning, comparisons, and calculations on data
"""
from typing import Dict, Any, List
import statistics


class AnalysisAgent:
    """
    Agent responsible for analytical reasoning and data processing.
    Performs comparisons, trend analysis, and generates summaries.
    """
    
    def __init__(self):
        self.name = "AnalysisAgent"
    
    def process(self, task: Dict[str, Any]) -> Dict[str, Any]:
        """
        Process an analysis task.
        
        Args:
            task: Dictionary with:
                - type: Type of analysis (compare, summarize, calculate, predict)
                - data: Input data from ResearchAgent or other sources
                - query: Original user query for context
                
        Returns:
            Result dictionary with analysis
        """
        analysis_type = task.get('type', 'summarize')
        data = task.get('data', {})
        query = task.get('query', '')
        
        if analysis_type == 'compare':
            return self._perform_comparison(data, query)
        elif analysis_type == 'summarize':
            return self._perform_summarization(data, query)
        elif analysis_type == 'calculate':
            return self._perform_calculation(data, query)
        elif analysis_type == 'recommend':
            return self._perform_recommendation(data, query)
        else:
            return self._perform_general_analysis(data, query)
    
    def _perform_comparison(self, data: Dict[str, Any], query: str) -> Dict[str, Any]:
        """Compare multiple items."""
        findings = data.get('findings', [])
        
        if len(findings) < 2:
            return {
                'success': False,
                'agent': self.name,
                'message': 'Need at least 2 items to compare',
                'confidence': 0.3
            }
        
        comparison_table = []
        common_attributes = set()
        
        # Extract common attributes
        for finding in findings:
            details = finding.get('data', {}).get('details', {})
            common_attributes.update(details.keys())
        
        # Create comparison
        for attr in common_attributes:
            row = {'attribute': attr}
            for finding in findings:
                topic = finding.get('topic', 'Unknown')
                value = finding.get('data', {}).get('details', {}).get(attr, 'N/A')
                row[topic] = value
            comparison_table.append(row)
        
        # Generate comparison summary
        topics = [f.get('topic', 'Unknown') for f in findings]
        summary = f"Comparison of {', '.join(topics)}:\n\n"
        
        for row in comparison_table[:5]:  # Show top 5 attributes
            attr = row['attribute']
            summary += f"**{attr.replace('_', ' ').title()}:**\n"
            for topic in topics:
                if topic in row:
                    summary += f"- {topic}: {row[topic]}\n"
            summary += "\n"
        
        return {
            'success': True,
            'agent': self.name,
            'analysis_type': 'comparison',
            'comparison_table': comparison_table,
            'summary': summary,
            'items_compared': len(findings),
            'message': f"Compared {len(findings)} items across {len(comparison_table)} attributes",
            'confidence': 0.88
        }
    
    def _perform_summarization(self, data: Dict[str, Any], query: str) -> Dict[str, Any]:
        """Summarize findings."""
        findings = data.get('findings', [])
        
        if not findings:
            return {
                'success': False,
                'agent': self.name,
                'message': 'No data to summarize',
                'confidence': 0.2
            }
        
        summaries = []
        for finding in findings:
            topic = finding.get('topic', 'Unknown')
            summary_text = finding.get('summary', '')
            source = finding.get('source', 'Unknown')
            
            summaries.append({
                'topic': topic,
                'summary': summary_text,
                'source': source
            })
        
        # Generate overall summary
        overall_summary = f"Analysis Summary:\n\n"
        for item in summaries:
            overall_summary += f"**{item['topic'].replace('_', ' ').title()}**: {item['summary']}\n\n"
        
        return {
            'success': True,
            'agent': self.name,
            'analysis_type': 'summarization',
            'summaries': summaries,
            'overall_summary': overall_summary,
            'items_analyzed': len(findings),
            'message': f"Summarized {len(findings)} knowledge items",
            'confidence': 0.85
        }
    
    def _perform_calculation(self, data: Dict[str, Any], query: str) -> Dict[str, Any]:
        """Perform calculations on data."""
        # Extract numeric data if available
        findings = data.get('findings', [])
        numeric_values = []
        
        for finding in findings:
            details = finding.get('data', {}).get('details', {})
            for key, value in details.items():
                if isinstance(value, (int, float)):
                    numeric_values.append({'key': key, 'value': value, 'topic': finding.get('topic')})
        
        if numeric_values:
            values = [v['value'] for v in numeric_values]
            calculations = {
                'mean': statistics.mean(values) if values else 0,
                'median': statistics.median(values) if values else 0,
                'min': min(values) if values else 0,
                'max': max(values) if values else 0,
                'count': len(values)
            }
            
            return {
                'success': True,
                'agent': self.name,
                'analysis_type': 'calculation',
                'calculations': calculations,
                'values': numeric_values,
                'message': f"Performed calculations on {len(values)} numeric values",
                'confidence': 0.90
            }
        else:
            return {
                'success': False,
                'agent': self.name,
                'message': 'No numeric data found for calculations',
                'confidence': 0.3
            }
    
    def _perform_recommendation(self, data: Dict[str, Any], query: str) -> Dict[str, Any]:
        """Generate recommendations based on data."""
        findings = data.get('findings', [])
        
        if not findings:
            return {
                'success': False,
                'agent': self.name,
                'message': 'Insufficient data for recommendations',
                'confidence': 0.2
            }
        
        # Simple recommendation logic based on confidence scores and data
        recommendations = []
        
        for finding in findings:
            topic = finding.get('topic', 'Unknown')
            confidence = finding.get('confidence', 0.5)
            data_obj = finding.get('data', {})
            details = data_obj.get('details', {})
            
            # Extract strengths and weaknesses if available
            strengths = details.get('strengths', [])
            weaknesses = details.get('weaknesses', [])
            
            score = confidence
            if strengths:
                score += len(strengths) * 0.02
            if weaknesses:
                score -= len(weaknesses) * 0.01
            
            recommendations.append({
                'option': topic,
                'score': min(score, 1.0),
                'strengths': strengths,
                'weaknesses': weaknesses,
                'summary': data_obj.get('summary', '')
            })
        
        # Sort by score
        recommendations.sort(key=lambda x: x['score'], reverse=True)
        
        # Generate recommendation text
        top_choice = recommendations[0] if recommendations else None
        recommendation_text = ""
        
        if top_choice:
            recommendation_text = f"**Top Recommendation: {top_choice['option'].replace('_', ' ').title()}**\n\n"
            recommendation_text += f"{top_choice['summary']}\n\n"
            
            if top_choice.get('strengths'):
                recommendation_text += "**Strengths:**\n"
                for strength in top_choice['strengths'][:3]:
                    recommendation_text += f"- {strength}\n"
                recommendation_text += "\n"
            
            if top_choice.get('weaknesses'):
                recommendation_text += "**Considerations:**\n"
                for weakness in top_choice['weaknesses'][:3]:
                    recommendation_text += f"- {weakness}\n"
        
        return {
            'success': True,
            'agent': self.name,
            'analysis_type': 'recommendation',
            'recommendations': recommendations,
            'top_recommendation': top_choice,
            'recommendation_text': recommendation_text,
            'message': f"Generated {len(recommendations)} recommendations",
            'confidence': 0.82
        }
    
    def _perform_general_analysis(self, data: Dict[str, Any], query: str) -> Dict[str, Any]:
        """Perform general analysis when specific type not specified."""
        findings = data.get('findings', [])
        
        analysis = {
            'total_findings': len(findings),
            'topics': [f.get('topic') for f in findings],
            'average_confidence': sum(f.get('confidence', 0) for f in findings) / len(findings) if findings else 0,
            'sources': list(set(f.get('source') for f in findings))
        }
        
        return {
            'success': True,
            'agent': self.name,
            'analysis_type': 'general',
            'analysis': analysis,
            'message': f"Analyzed {len(findings)} findings",
            'confidence': 0.75
        }
