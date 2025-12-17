"""
Flask Backend API for Multi-Agent Chat System
Provides REST endpoint for frontend communication
"""
from flask import Flask, request, jsonify
from flask_cors import CORS
import sys
import os

# Add parent directory to path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from agents.coordinator import CoordinatorAgent

app = Flask(__name__)
CORS(app)  # Enable CORS for frontend access

# Initialize coordinator
coordinator = CoordinatorAgent()


@app.route('/')
def index():
    """API health check endpoint."""
    return jsonify({
        'status': 'running',
        'service': 'Multi-Agent Chat System',
        'version': '1.0',
        'endpoints': {
            '/ask': 'POST - Submit a query to the agent system'
        }
    })


@app.route('/ask', methods=['POST'])
def ask():
    """
    Main endpoint for processing user queries.
    
    Request JSON:
        {
            "query": "User's question here"
        }
    
    Response JSON:
        {
            "success": true/false,
            "response": "Agent system response",
            "confidence": 0.0-1.0,
            "trace": [...],  // Agent collaboration trace
            "agents_used": [...],  // List of agents involved
            "error": "Error message if failed"
        }
    """
    try:
        # Validate request
        if not request.json:
            return jsonify({
                'success': False,
                'error': 'Request must be JSON'
            }), 400
        
        query = request.json.get('query')
        
        if not query:
            return jsonify({
                'success': False,
                'error': 'Missing required field: query'
            }), 400
        
        if not isinstance(query, str) or len(query.strip()) == 0:
            return jsonify({
                'success': False,
                'error': 'Query must be a non-empty string'
            }), 400
        
        # Process query through coordinator
        result = coordinator.process_query(query.strip())
        
        # Format trace for frontend
        formatted_trace = []
        for entry in result.get('trace', []):
            formatted_trace.append({
                'timestamp': entry['timestamp'],
                'agent': entry['agent'],
                'message': entry['message'],
                'level': entry.get('level', 'INFO')
            })
        
        # Return response
        return jsonify({
            'success': result.get('success', True),
            'response': result.get('response', ''),
            'confidence': result.get('confidence', 0.0),
            'trace': formatted_trace,
            'agents_used': result.get('agents_used', [])
        }), 200
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': f'Server error: {str(e)}',
            'response': 'An unexpected error occurred while processing your query.',
            'confidence': 0.0,
            'trace': [],
            'agents_used': []
        }), 500


@app.route('/health', methods=['GET'])
def health():
    """Health check endpoint."""
    return jsonify({
        'status': 'healthy',
        'coordinator': 'ready',
        'agents': {
            'memory': 'ready',
            'research': 'ready',
            'analysis': 'ready'
        }
    })


if __name__ == '__main__':
    print("=" * 60)
    print("Multi-Agent Chat System - Backend Server")
    print("=" * 60)
    print(f"Starting Flask server on http://localhost:5000")
    print(f"")
    print(f"Endpoints:")
    print(f"  GET  / - API information")
    print(f"  POST /ask - Submit queries")
    print(f"  GET  /health - Health check")
    print(f"")
    print(f"Active Agents:")
    print(f"  - Coordinator (orchestration)")
    print(f"  - MemoryAgent (storage & retrieval)")
    print(f"  - ResearchAgent (knowledge base)")
    print(f"  - AnalysisAgent (reasoning & analysis)")
    print("=" * 60)
    print()
    
    app.run(debug=True, host='0.0.0.0', port=5000)
