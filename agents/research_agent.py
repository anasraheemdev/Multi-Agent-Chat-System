"""
Research Agent
Simulates information retrieval using a mock knowledge base
Enhanced with Groq API for real AI-powered research
"""
from typing import Dict, Any, List
import re
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()


class ResearchAgent:
    """
    Agent responsible for retrieving information from a knowledge base.
    Uses Groq API if available, falls back to mock knowledge base.
    """
    
    def __init__(self):
        self.name = "ResearchAgent"
        self.knowledge_base = self._initialize_knowledge_base()
        
        # Initialize Groq API if enabled
        self.use_groq = os.getenv('USE_GROQ', 'false').lower() == 'true'
        self.groq_client = None
        
        if self.use_groq:
            try:
                from groq import Groq
                api_key = os.getenv('GROQ_API_KEY')
                if api_key:
                    # Simple initialization with just API key
                    self.groq_client = Groq(api_key=api_key)
                    self.groq_model = os.getenv('GROQ_MODEL', 'llama-3.1-70b-versatile')
                    print(f"✓ Groq API initialized successfully with model: {self.groq_model}")
                else:
                    print("⚠ Groq API key not found in .env file")
                    self.use_groq = False
            except ImportError:
                print("⚠ Groq package not installed. Run: pip install groq")
                self.use_groq = False
            except Exception as e:
                print(f"⚠ Groq initialization error: {e}")
                print("   Falling back to mock knowledge base")
                self.use_groq = False
    
    def _initialize_knowledge_base(self) -> Dict[str, Dict[str, Any]]:
        """Initialize mock knowledge base with deterministic data."""
        return {
            'python': {
                'summary': 'Python is a high-level, interpreted programming language known for its simplicity and readability.',
                'details': {
                    'created': '1991',
                    'creator': 'Guido van Rossum',
                    'paradigm': 'Multi-paradigm: object-oriented, procedural, functional',
                    'use_cases': ['Web development', 'Data science', 'Machine learning', 'Automation', 'Scientific computing'],
                    'strengths': ['Easy to learn', 'Large ecosystem', 'Versatile', 'Strong community'],
                    'weaknesses': ['Slower than compiled languages', 'GIL limitations for threading']
                },
                'source': 'Python Official Documentation',
                'confidence': 0.95
            },
            'javascript': {
                'summary': 'JavaScript is a high-level, interpreted programming language primarily used for web development.',
                'details': {
                    'created': '1995',
                    'creator': 'Brendan Eich',
                    'paradigm': 'Multi-paradigm: event-driven, functional, imperative',
                    'use_cases': ['Frontend web development', 'Backend (Node.js)', 'Mobile apps', 'Desktop apps'],
                    'strengths': ['Runs in browsers', 'Asynchronous programming', 'Large ecosystem (npm)', 'Full-stack development'],
                    'weaknesses': ['Type safety issues', 'Callback hell', 'Browser compatibility']
                },
                'source': 'MDN Web Docs',
                'confidence': 0.95
            },
            'machine_learning': {
                'summary': 'Machine learning is a subset of AI that enables systems to learn and improve from experience without explicit programming.',
                'details': {
                    'types': ['Supervised learning', 'Unsupervised learning', 'Reinforcement learning'],
                    'applications': ['Image recognition', 'Natural language processing', 'Recommendation systems', 'Autonomous vehicles'],
                    'popular_frameworks': ['TensorFlow', 'PyTorch', 'scikit-learn', 'Keras'],
                    'challenges': ['Data quality', 'Overfitting', 'Computational cost', 'Interpretability']
                },
                'source': 'Machine Learning Research Papers',
                'confidence': 0.90
            },
            'ai_trends': {
                'summary': 'Current AI trends include large language models, generative AI, and edge AI deployment.',
                'details': {
                    'trends_2024': [
                        {'name': 'Large Language Models (LLMs)', 'description': 'Advanced models like GPT-4, Claude for text generation', 'impact': 'High'},
                        {'name': 'Generative AI', 'description': 'AI systems creating images, video, music', 'impact': 'High'},
                        {'name': 'Edge AI', 'description': 'Running AI models on edge devices', 'impact': 'Medium'},
                        {'name': 'AI Safety & Ethics', 'description': 'Focus on responsible AI development', 'impact': 'High'},
                        {'name': 'Multimodal AI', 'description': 'AI understanding multiple data types', 'impact': 'Medium'}
                    ]
                },
                'source': 'AI Research Publications 2024',
                'confidence': 0.85
            },
            'aws': {
                'summary': 'Amazon Web Services (AWS) is a comprehensive cloud computing platform offering over 200 services.',
                'details': {
                    'founded': '2006',
                    'market_share': 'Market leader (~32%)',
                    'strengths': ['Most mature platform', 'Extensive service catalog', 'Global infrastructure', 'Strong enterprise support'],
                    'weaknesses': ['Complex pricing', 'Steep learning curve', 'Can be expensive'],
                    'popular_services': ['EC2', 'S3', 'Lambda', 'RDS', 'DynamoDB']
                },
                'source': 'AWS Documentation',
                'confidence': 0.93
            },
            'azure': {
                'summary': 'Microsoft Azure is a cloud computing platform with strong integration with Microsoft products.',
                'details': {
                    'founded': '2010',
                    'market_share': 'Second place (~23%)',
                    'strengths': ['Microsoft ecosystem integration', 'Hybrid cloud capabilities', 'Enterprise features', 'Azure AD'],
                    'weaknesses': ['Less mature than AWS', 'Regional availability', 'Documentation quality varies'],
                    'popular_services': ['Virtual Machines', 'Azure Functions', 'Cosmos DB', 'Azure Kubernetes Service']
                },
                'source': 'Azure Documentation',
                'confidence': 0.92
            },
            'gcp': {
                'summary': 'Google Cloud Platform (GCP) is known for its data analytics and machine learning capabilities.',
                'details': {
                    'founded': '2008',
                    'market_share': 'Third place (~10%)',
                    'strengths': ['Strong in ML/AI', 'BigQuery for analytics', 'Kubernetes (GKE)', 'Competitive pricing'],
                    'weaknesses': ['Smaller service catalog', 'Less enterprise adoption', 'Fewer regions'],
                    'popular_services': ['Compute Engine', 'BigQuery', 'Cloud Functions', 'Vertex AI']
                },
                'source': 'GCP Documentation',
                'confidence': 0.91
            },
            'startup_cloud': {
                'summary': 'For startups, cloud provider choice depends on budget, technical needs, and growth plans.',
                'details': {
                    'recommendations': {
                        'best_for_startups': 'AWS or GCP',
                        'reasons': [
                            'AWS: Free tier, extensive marketplace, startup credits program',
                            'GCP: Competitive pricing, excellent for data-driven startups, generous free tier',
                            'Azure: Best if already in Microsoft ecosystem'
                        ],
                        'factors': ['Cost', 'Ease of use', 'Scalability', 'Support', 'Free tier offerings']
                    }
                },
                'source': 'Startup Cloud Strategy Reports',
                'confidence': 0.87
            }
        }
    
    def process(self, task: Dict[str, Any]) -> Dict[str, Any]:
        """
        Process a research task.
        
        Args:
            task: Dictionary with:
                - query: The search query
                - topics: Optional list of specific topics to search
                
        Returns:
            Result dictionary with findings
        """
        query = task.get('query', '').lower()
        topics = task.get('topics', [])
        
        # Try Groq API first if enabled
        if self.use_groq and self.groq_client:
            try:
                groq_result = self._research_with_groq(query)
                if groq_result:
                    return groq_result
            except Exception as e:
                print(f"⚠ Groq API error: {e}, falling back to mock knowledge base")
        
        # Fallback to mock knowledge base
        keywords = self._extract_keywords(query)
        findings = self._search_knowledge_base(keywords, topics)
        
        if findings:
            # Calculate confidence based on match quality
            confidence = sum(f['confidence'] for f in findings) / len(findings)
            
            return {
                'success': True,
                'agent': self.name,
                'query': task.get('query'),
                'findings': findings,
                'count': len(findings),
                'message': f"Found {len(findings)} relevant knowledge base entries",
                'confidence': confidence
            }
        else:
            return {
                'success': False,
                'agent': self.name,
                'query': task.get('query'),
                'findings': [],
                'count': 0,
                'message': "No relevant information found in knowledge base",
                'confidence': 0.2
            }
    
    def _research_with_groq(self, query: str) -> Dict[str, Any]:
        """Use Groq API to research the query."""
        try:
            print(f"🔍 Attempting Groq API call for query: {query[:50]}...")
            
            # Create a detailed research prompt
            prompt = f"""You are a research assistant. Provide a comprehensive, accurate answer to the following query:

Query: {query}

Instructions:
- Provide factual, well-researched information
- Include key details, facts, and context
- Be concise but thorough
- Use clear, professional language
- If comparing multiple items, provide balanced analysis

Answer:"""
            
            # Call Groq API
            print(f"📡 Calling Groq API with model: {self.groq_model}")
            completion = self.groq_client.chat.completions.create(
                model=self.groq_model,
                messages=[
                    {"role": "system", "content": "You are an expert research assistant providing accurate, comprehensive information."},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.7,
                max_tokens=1024,
            )
            
            response_text = completion.choices[0].message.content
            print(f"✅ Groq API response received ({len(response_text)} characters)")
            
            # Package the Groq response as a finding
            return {
                'success': True,
                'agent': self.name,
                'query': query,
                'findings': [{
                    'topic': 'groq_research',
                    'data': {'source': 'Groq AI', 'details': {}},
                    'summary': response_text,
                    'source': f'Groq AI ({self.groq_model})',
                    'confidence': 0.95
                }],
                'count': 1,
                'message': "Generated AI-powered research response",
                'confidence': 0.95
            }
            
        except Exception as e:
            print(f"❌ Groq API error: {type(e).__name__}: {e}")
            import traceback
            traceback.print_exc()
            return None
    
    def _extract_keywords(self, query: str) -> List[str]:
        """Extract keywords from query."""
        # Simple keyword extraction
        words = re.findall(r'\w+', query.lower())
        # Remove common words
        stop_words = {'what', 'is', 'the', 'a', 'an', 'how', 'why', 'when', 'where', 'which', 
                     'who', 'for', 'and', 'or', 'but', 'in', 'on', 'at', 'to', 'from', 'about'}
        keywords = [w for w in words if w not in stop_words and len(w) > 2]
        return keywords
    
    def _search_knowledge_base(self, keywords: List[str], topics: List[str] = None) -> List[Dict[str, Any]]:
        """Search the knowledge base for matching entries."""
        results = []
        seen_keys = set()
        
        # If specific topics provided, search only those
        if topics:
            for topic in topics:
                if topic in self.knowledge_base and topic not in seen_keys:
                    seen_keys.add(topic)
                    results.append({
                        'topic': topic,
                        'data': self.knowledge_base[topic],
                        'summary': self.knowledge_base[topic]['summary'],
                        'source': self.knowledge_base[topic]['source'],
                        'confidence': self.knowledge_base[topic]['confidence']
                    })
        
        # Search by keywords - only if we don't have topics or need more results
        if not topics and keywords:
            for keyword in keywords:
                for key, value in self.knowledge_base.items():
                    # Check if keyword matches the topic key or appears in the summary
                    if (keyword in key or keyword in value['summary'].lower()) and key not in seen_keys:
                        seen_keys.add(key)
                        results.append({
                            'topic': key,
                            'data': value,
                            'summary': value['summary'],
                            'source': value['source'],
                            'confidence': value['confidence']
                        })
        
        return results
