# Multi-Agent Chat System

A sophisticated chat system powered by multiple specialized AI agents that collaborate to answer user queries. The system features a Coordinator agent that orchestrates three worker agents (Research, Analysis, Memory) to provide comprehensive, well-reasoned responses.

## 🏗️ System Architecture

### Agent Overview

```mermaid
graph TD
    User[User Query] --> Coordinator[Coordinator Agent]
    Coordinator --> Research[Research Agent]
    Coordinator --> Analysis[Analysis Agent]
    Coordinator --> Memory[Memory Agent]
    Research --> Memory
    Analysis --> Memory
    Memory --> Coordinator
    Research --> Coordinator
    Analysis --> Coordinator
    Coordinator --> Response[Final Response]
```

### Agent Responsibilities

#### 🎯 Coordinator Agent
The central orchestrator managing all system operations:
- **Query Analysis**: Analyzes complexity and determines required agents
- **Task Decomposition**: Breaks down complex queries into subtasks
- **Agent Routing**: Routes messages between agents (agents only communicate via Coordinator)
- **Response Merging**: Combines outputs from multiple agents into coherent responses
- **Error Handling**: Manages failures and provides graceful fallbacks
- **Trace Logging**: Records all decisions and agent interactions

#### 🔍 Research Agent
Information retrieval specialist with mock knowledge base:
- Simulates information lookup from a preloaded knowledge base
- Covers domains: programming languages, AI trends, cloud providers, and more
- Returns structured data with source attribution
- Assigns confidence scores based on match quality
- Integrates with Memory Agent to store findings

#### 📊 Analysis Agent
Reasoning and analytical processing:
- **Comparison**: Multi-item comparisons across attributes
- **Summarization**: Generates concise summaries from research data
- **Calculation**: Performs statistical analysis on numeric data
- **Recommendation**: Provides recommendations with pros/cons analysis
- Consumes Research Agent output for analysis

#### 🧠 Memory Agent
Long-term memory management:
- **Storage**: Stores conversations, knowledge entries, and agent states
- **Retrieval**: Vector similarity search + keyword/metadata filtering
- **Context**: Provides historical context for queries
- **Deduplication**: Prevents redundant research work

## 🗂️ Memory System Design

### Vector Store
- **Technology**: TF-IDF vectorization with cosine similarity
- **Features**: Semantic search, metadata attachment, pluggable architecture
- **Upgradability**: Designed to easily swap to FAISS, Chroma, or sentence-transformers

### Metadata Store
- **Tracking**: Timestamps, agent sources, confidence scores, topics
- **Querying**: Filter by agent, time range, topic, confidence threshold
- **Purpose**: Structured access to conversation history and knowledge base

### Storage Flow
```
User Query → ResearchAgent finds info → MemoryAgent stores with metadata
           ↓
    Next similar query → MemoryAgent retrieves → Faster response
```

## 🔄 Task Flow & Agent Sequence

### Simple Query Example
**Query**: "What is Python?"

1. **Coordinator** analyzes query → complexity: simple
2. **Coordinator** plans: ResearchAgent → MemoryAgent (store)
3. **ResearchAgent** searches knowledge base → finds Python entry
4. **MemoryAgent** stores result
5. **Coordinator** merges → returns response with confidence

### Complex Query Example
**Query**: "Compare Python and JavaScript for web development"

1. **Coordinator** analyzes → complexity: complex, indicators: comparison
2. **Coordinator** plans: ResearchAgent → AnalysisAgent (compare) → MemoryAgent
3. **ResearchAgent** retrieves data for both languages
4. **AnalysisAgent** performs comparison across attributes
5. **MemoryAgent** stores findings
6. **Coordinator** merges comparison table → returns detailed response

### Memory Recall Example
**Query**: "What did we discuss before?"

1. **Coordinator** detects memory recall intent
2. **MemoryAgent** searches past conversations with vector similarity
3. **Coordinator** formats and returns relevant history

## 🌐 Backend API

### Technology
- **Framework**: Flask 3.0
- **CORS**: Enabled for frontend access
- **Port**: 5000

### Endpoints

#### `POST /ask`
Submit a query to the agent system.

**Request**:
```json
{
  "query": "Your question here"
}
```

**Response**:
```json
{
  "success": true,
  "response": "Agent system response",
  "confidence": 0.85,
  "trace": [
    {
      "timestamp": "2024-...",
      "agent": "Coordinator",
      "message": "Received query",
      "level": "INFO"
    }
  ],
  "agents_used": ["ResearchAgent", "AnalysisAgent"]
}
```

#### `GET /health`
Check backend health status.

## 💻 Frontend Interface

### Technology Stack
- **HTML**: Pure semantic HTML5
- **CSS**: Modern dark theme with gradients and animations
- **JavaScript**: Vanilla JS (no frameworks)

### Features
- **Chat Interface**: Clean message display with user/agent bubbles
- **Confidence Badges**: Visual confidence indicators (High/Medium/Low)
- **Agent Trace Panel**: Collapsible view of agent collaboration
- **Loading States**: Smooth loading animations
- **Error Handling**: User-friendly error messages
- **Responsive**: Mobile-friendly design

### Usage
1. Type your question in the input box
2. Click "Send" or press Enter
3. View the response with confidence score
4. Expand "Agent Collaboration Trace" to see detailed agent activity

## 🚀 Getting Started

### Prerequisites
- Python 3.8+
- pip

### Installation

1. **Install Dependencies**
```bash
pip install -r requirements.txt
```

### Running the System

#### Option 1: Backend + Frontend (Full System)

1. **Start Backend Server**
```bash
python backend/app.py
```
Server will start on http://localhost:5000

2. **Open Frontend**
- Open `frontend/index.html` in your web browser
- Or use a simple HTTP server:
```bash
# Python 3
python -m http.server 8000 --directory frontend

# Then visit http://localhost:8000
```

#### Option 2: Test Scenarios Only

Run all test scenarios without the web interface:

```bash
python tests/run_scenarios.py
```

This will:
- Execute all 5 test scenarios
- Print detailed traces to console
- Save outputs to `outputs/` directory

## 🧪 Test Scenarios

### 1. Simple Query
**Query**: "What is Python?"

**Tests**: Basic Research Agent lookup and response formatting

### 2. Complex Research + Analysis
**Query**: "Compare Python and JavaScript for web development"

**Tests**: ResearchAgent + AnalysisAgent collaboration with comparison logic

### 3. Memory Recall
**Queries**: 
1. "What is machine learning?" (to populate memory)
2. "What did we discuss before?" (to test recall)

**Tests**: Memory storage and vector similarity retrieval

### 4. Multi-Step Task
**Query**: "Research AI trends and analyze which one is most promising"

**Tests**: Task decomposition, sequential agent execution, recommendation generation

### 5. Collaborative Comparison & Recommendation
**Query**: "Compare cloud providers AWS, Azure, and GCP, and recommend the best for startups"

**Tests**: All agents working together - research, comparison, and recommendation

## 📁 Project Structure

```
├── agents/
│   ├── coordinator.py          # Central orchestrator
│   ├── research_agent.py       # Information retrieval
│   ├── analysis_agent.py       # Reasoning & analysis
│   └── memory_agent.py         # Memory management
├── memory/
│   ├── vector_store.py         # TF-IDF vector similarity search
│   └── metadata_store.py       # Structured metadata storage
├── backend/
│   └── app.py                  # Flask REST API
├── frontend/
│   ├── index.html              # Chat interface structure
│   ├── style.css               # Modern dark theme styling
│   └── script.js               # API communication & UI logic
├── tests/
│   └── run_scenarios.py        # All 5 test scenarios
├── outputs/
│   ├── simple_query.txt        # Test outputs
│   ├── complex_query.txt
│   ├── memory_test.txt
│   ├── multi_step.txt
│   └── collaborative.txt
├── requirements.txt            # Python dependencies
└── README.md                   # This file
```

## 🎯 Design Decisions

### Why TF-IDF Instead of Embeddings?
- **Simplicity**: No external dependencies or model downloads
- **Academic**: Demonstrates core IR concepts clearly
- **Upgradeable**: Easy to swap to sentence-transformers or FAISS later
- **Deterministic**: Reproducible results for testing

### Why Flask Instead of FastAPI?
- **Simplicity**: Minimal setup, widely known
- **Educational**: Clear code for academic projects
- **Sufficient**: Meets all requirements without complexity

### Agent Communication Model
- **Hub-and-Spoke**: All communication through Coordinator
- **Benefits**: Clear tracing, easier debugging, prevents circular dependencies
- **Trade-off**: Slightly more overhead, but better observability

### Memory Design
- **Dual Storage**: Vector + Metadata for flexibility
- **Vector**: Semantic similarity ("find related queries")
- **Metadata**: Structured queries ("find all ResearchAgent entries")

## 🔮 Optional LLM Integration

The system is designed to work entirely with mock data, but can be enhanced with real LLMs:

### Integration Points

1. **Research Agent**: Replace mock knowledge base with RAG (Retrieval-Augmented Generation)
2. **Analysis Agent**: Use LLM for deeper reasoning and comparisons
3. **Coordinator**: LLM-powered query understanding and planning

### Suggested Approach
```python
# In research_agent.py
from openai import OpenAI  # or any LLM library

def _search_with_llm(self, query):
    response = llm.chat.completions.create(
        model="gpt-4",
        messages=[{"role": "user", "content": f"Research: {query}"}]
    )
    return response.choices[0].message.content
```

### Fallback Behavior
- If LLM API fails → Use mock knowledge base
- If LLM is slow → Show progress in trace
- If LLM is unavailable → System still works with deterministic mock data

## 🛠️ Development

### Adding New Knowledge
Edit `agents/research_agent.py` → `_initialize_knowledge_base()` method:

```python
'your_topic': {
    'summary': 'Brief description',
    'details': {
        'key': 'value'
    },
    'source': 'Source name',
    'confidence': 0.9
}
```

### Adding New Analysis Types
Edit `agents/analysis_agent.py` → Add new method in `process()`:

```python
elif analysis_type == 'your_type':
    return self._your_analysis_method(data, query)
```

## 📊 Performance Considerations

- **Vector Search**: O(n) with current TF-IDF (upgrade to FAISS for O(log n))
- **Memory Growth**: Unbounded (add periodic cleanup for production)
- **Concurrent Requests**: Single-threaded Flask (use gunicorn for production)

## 📝 License

This project is created for academic purposes as part of a Knowledge Representation and Reasoning assignment.

## 🙏 Acknowledgments

Built with:
- Flask (web framework)
- scikit-learn (TF-IDF vectorization)
- NumPy (numerical operations)

---

**Ready for GitHub submission and demo video!** 🚀
