"""
Simple demonstration of the AI Assistant capabilities
This script shows how to use the AI programmatically
"""

import sys
import asyncio
from pathlib import Path

# Add the src directory to the Python path
sys.path.append(str(Path(__file__).parent / "src"))

from core.ai_model import ai_model
from core.training import training_interface
from core.knowledge_base import knowledge_base
from internet.web_scraper import web_scraper

async def demo_basic_chat():
    """Demonstrate basic chat functionality"""
    print("\n🤖 Basic Chat Demo")
    print("-" * 30)
    
    # Load model if not already loaded
    if not ai_model.is_loaded():
        print("Loading AI model...")
        success = ai_model.load_model()
        if not success:
            print("⚠️ Model loading failed. Using fallback responses.")
    
    # Test questions
    questions = [
        "Hello, how are you?",
        "What can you help me with?",
        "What is Python programming?",
        "How do you learn new things?"
    ]
    
    for question in questions:
        print(f"\n👤 User: {question}")
        response = ai_model.generate_response(question)
        print(f"🤖 AI: {response}")

def demo_knowledge_search():
    """Demonstrate knowledge base search"""
    print("\n📚 Knowledge Base Demo")
    print("-" * 30)
    
    # Add some sample knowledge
    sample_knowledge = [
        {
            "title": "FastAPI Basics",
            "content": "FastAPI is a modern, fast web framework for building APIs with Python. It provides automatic API documentation, type hints support, and high performance.",
            "category": "programming"
        },
        {
            "title": "Machine Learning Overview",
            "content": "Machine learning is a method of data analysis that automates analytical model building. It uses algorithms that iteratively learn from data without being explicitly programmed.",
            "category": "ai"
        }
    ]
    
    print("Adding sample knowledge...")
    for item in sample_knowledge:
        knowledge_base.add_knowledge(
            title=item["title"],
            content=item["content"],
            category=item["category"]
        )
    
    # Search for knowledge
    search_queries = ["FastAPI", "machine learning", "programming"]
    
    for query in search_queries:
        print(f"\n🔍 Searching for: {query}")
        results = knowledge_base.search_knowledge(query, limit=2)
        
        if results:
            for result in results:
                print(f"  📄 {result.get('title', 'No title')}")
                print(f"      {result.get('content', '')[:100]}...")
        else:
            print("  No results found")

def demo_web_search():
    """Demonstrate web search functionality"""
    print("\n🌐 Web Search Demo")
    print("-" * 30)
    
    try:
        # Simple web search
        query = "Python programming tutorial"
        print(f"🔍 Searching web for: {query}")
        
        results = web_scraper.search_web(query, num_results=3)
        
        if results:
            print(f"Found {len(results)} results:")
            for i, result in enumerate(results, 1):
                print(f"  {i}. {result.get('title', 'No title')}")
                print(f"     URL: {result.get('url', '')}")
                print(f"     {result.get('snippet', '')[:100]}...")
                print()
        else:
            print("No results found")
            
    except Exception as e:
        print(f"⚠️ Web search failed: {e}")
        print("This might be due to network connectivity or missing dependencies")

def demo_training_system():
    """Demonstrate the training system"""
    print("\n🎓 Training System Demo")
    print("-" * 30)
    
    # Start a training session
    session_id = training_interface.start_training_session("demo", "Demonstration Session")
    print(f"Started training session: {session_id}")
    
    # Add training examples
    examples = [
        {
            "question": "What is the capital of France?",
            "answer": "The capital of France is Paris.",
            "tags": ["geography", "france"]
        },
        {
            "question": "How do you print in Python?",
            "answer": "You can print in Python using the print() function. For example: print('Hello, World!')",
            "tags": ["python", "programming"]
        }
    ]
    
    print("\nAdding training examples...")
    for example in examples:
        example_id = training_interface.provide_example(
            user_question=example["question"],
            expected_answer=example["answer"],
            tags=example["tags"]
        )
        print(f"  ✅ Added example {example_id}: {example['question']}")
    
    # Record some conversations
    conversations = [
        ("Hi there!", "Hello! How can I help you today?"),
        ("Thanks for your help", "You're welcome! I'm always here to help.")
    ]
    
    print("\nRecording conversations...")
    for user_msg, ai_msg in conversations:
        conv_id = training_interface.record_conversation(user_msg, ai_msg)
        print(f"  ✅ Recorded conversation {conv_id}")
    
    # Show training progress
    progress = training_interface.get_training_progress()
    print(f"\n📊 Training Progress:")
    print(f"  • Conversations: {progress['total_conversations']}")
    print(f"  • Examples: {progress['total_examples']}")
    print(f"  • Knowledge items: {progress['total_knowledge']}")

def demo_system_status():
    """Show system status information"""
    print("\n📊 System Status Demo")
    print("-" * 30)
    
    # AI Model status
    model_info = ai_model.get_model_info()
    print(f"🤖 AI Model:")
    print(f"  • Name: {model_info['name']}")
    print(f"  • Type: {model_info['type']}")
    print(f"  • Loaded: {model_info['loaded']}")
    print(f"  • Temperature: {model_info['temperature']}")
    
    # Knowledge base stats
    kb_stats = knowledge_base.get_stats()
    print(f"\n📚 Knowledge Base:")
    print(f"  • Total items: {kb_stats['total_items']}")
    print(f"  • Categories: {', '.join(kb_stats['categories']) if kb_stats['categories'] else 'None'}")
    print(f"  • Vector DB available: {kb_stats['vector_db_available']}")
    
    # Training stats
    training_stats = training_interface.get_training_progress()
    print(f"\n🎓 Training Data:")
    print(f"  • Conversations: {training_stats['total_conversations']}")
    print(f"  • Examples: {training_stats['total_examples']}")
    print(f"  • Knowledge: {training_stats['total_knowledge']}")

async def main():
    """Main demonstration function"""
    print("🚀 AI Assistant Demonstration")
    print("=" * 50)
    print("This demo shows the key capabilities of your AI assistant.")
    print("Note: Some features may require additional setup (models, internet, etc.)")
    
    try:
        # Run demonstrations
        await demo_basic_chat()
        demo_knowledge_search()
        demo_web_search()
        demo_training_system()
        demo_system_status()
        
        print("\n" + "="*50)
        print("✅ Demonstration complete!")
        print("\n🎯 Next Steps:")
        print("1. Run: python src/api/main.py")
        print("2. Open: http://localhost:8000")
        print("3. Start chatting with your AI!")
        
        print("\n💡 Pro Tips:")
        print("• Train the AI with examples relevant to your domain")
        print("• Use the web interface for easier interaction")
        print("• Check the logs for debugging information")
        print("• The AI learns from every conversation")
        
    except KeyboardInterrupt:
        print("\n❌ Demo cancelled by user")
    except Exception as e:
        print(f"\n❌ Demo failed: {e}")
        print("Make sure you've run setup.py and installed dependencies")
        print("Some features may not work without proper configuration")

if __name__ == "__main__":
    asyncio.run(main())
