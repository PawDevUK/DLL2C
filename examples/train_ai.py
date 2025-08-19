"""
Example script demonstrating how to train the AI assistant
Run this script to populate the AI with initial training data
"""

import sys
from pathlib import Path

# Add the src directory to the Python path
sys.path.append(str(Path(__file__).parent.parent / "src"))

from src.core.training import training_interface
from src.core.knowledge_base import knowledge_base

def add_basic_training_examples():
    """Add basic training examples"""
    print("Adding basic training examples...")
    
    # Start a training session
    session_id = training_interface.start_training_session("initial_setup", "Basic AI Training")
    
    # Programming examples
    programming_examples = [
        {
            "question": "What is Python?",
            "answer": "Python is a high-level, interpreted programming language known for its simplicity and readability. It's widely used for web development, data analysis, artificial intelligence, and automation.",
            "tags": ["programming", "python", "basics"]
        },
        {
            "question": "How do you create a function in Python?",
            "answer": "You create a function in Python using the 'def' keyword followed by the function name and parameters. For example: def my_function(param1, param2): return param1 + param2",
            "tags": ["programming", "python", "functions"]
        },
        {
            "question": "What is machine learning?",
            "answer": "Machine learning is a subset of artificial intelligence that enables computers to learn and improve from experience without being explicitly programmed. It uses algorithms to analyze data, identify patterns, and make predictions or decisions.",
            "tags": ["ai", "machine-learning", "basics"]
        }
    ]
    
    for example in programming_examples:
        training_interface.provide_example(
            user_question=example["question"],
            expected_answer=example["answer"],
            tags=example["tags"]
        )
    
    # General knowledge examples
    general_examples = [
        {
            "question": "What is the weather like today?",
            "answer": "I can help you check the weather! Please provide your location, and I'll search for current weather information using my internet access capabilities.",
            "tags": ["weather", "information", "help"]
        },
        {
            "question": "Can you search the web for information?",
            "answer": "Yes! I have internet access and can search the web for real-time information. I can browse websites, read news articles, and gather current data to help answer your questions.",
            "tags": ["web-search", "capabilities", "internet"]
        },
        {
            "question": "How do you learn new things?",
            "answer": "I learn through training examples, feedback, and by processing information from the internet. You can teach me by providing examples, correcting my responses, and adding knowledge to my database.",
            "tags": ["learning", "training", "ai"]
        }
    ]
    
    for example in general_examples:
        training_interface.provide_example(
            user_question=example["question"],
            expected_answer=example["answer"],
            tags=example["tags"]
        )
    
    print(f"✅ Added {len(programming_examples) + len(general_examples)} training examples")

def add_initial_knowledge():
    """Add initial knowledge to the knowledge base"""
    print("Adding initial knowledge...")
    
    knowledge_items = [
        {
            "title": "About This AI Assistant",
            "content": "This is a local AI assistant with training capabilities, internet access, and real-time information retrieval. It can be trained by AI assistants and human users, search the web for current information, and maintain a knowledge base for quick reference.",
            "category": "system",
            "importance": 3
        },
        {
            "title": "Python Programming Basics",
            "content": "Python is a versatile programming language. Key concepts include: variables (x = 5), functions (def my_func():), classes (class MyClass:), loops (for i in range(10):), conditionals (if condition:), and data structures like lists [1,2,3], dictionaries {'key': 'value'}, and tuples (1,2,3).",
            "category": "programming",
            "importance": 2
        },
        {
            "title": "Machine Learning Concepts",
            "content": "Machine Learning includes supervised learning (labeled data), unsupervised learning (pattern discovery), and reinforcement learning (reward-based). Common algorithms include linear regression, decision trees, neural networks, and clustering. Popular libraries include scikit-learn, TensorFlow, and PyTorch.",
            "category": "ai",
            "importance": 2
        },
        {
            "title": "Web Development with FastAPI",
            "content": "FastAPI is a modern web framework for Python. Key features: automatic API documentation, type hints, async support, and high performance. Basic usage: from fastapi import FastAPI; app = FastAPI(); @app.get('/') def read_root(): return {'Hello': 'World'}",
            "category": "web-development",
            "importance": 1
        },
        {
            "title": "AI Assistant Capabilities",
            "content": "This AI assistant can: 1) Chat and answer questions using local models, 2) Search the internet for real-time information, 3) Learn from training examples and feedback, 4) Maintain a vector-based knowledge base, 5) Process RSS feeds for news updates, 6) Scrape web content for information extraction.",
            "category": "capabilities",
            "importance": 3
        }
    ]
    
    for item in knowledge_items:
        knowledge_base.add_knowledge(
            title=item["title"],
            content=item["content"],
            category=item["category"],
            importance_score=item["importance"]
        )
    
    print(f"✅ Added {len(knowledge_items)} knowledge items")

def demonstrate_conversation_training():
    """Demonstrate how to train through conversations"""
    print("Demonstrating conversation training...")
    
    # Simulate some conversations
    conversations = [
        {
            "user": "Hello, how are you?",
            "assistant": "Hello! I'm doing well, thank you for asking. I'm here to help you with questions, search for information, or learn new things. How can I assist you today?"
        },
        {
            "user": "What can you do?",
            "assistant": "I can help you in several ways: answer questions using my knowledge base, search the internet for current information, learn from examples you provide, process news feeds, and engage in conversations. I'm designed to be a helpful AI assistant that continuously learns and improves."
        },
        {
            "user": "Can you write code?",
            "assistant": "Yes, I can help with programming! I can write code in various languages including Python, JavaScript, and others. I can explain programming concepts, help debug code, suggest best practices, and provide examples. What programming task would you like help with?"
        }
    ]
    
    for conv in conversations:
        conv_id = training_interface.record_conversation(
            user_input=conv["user"],
            assistant_response=conv["assistant"]
        )
        
        # Provide positive feedback for these examples
        training_interface.provide_feedback(conv_id, score=5, notes="Good example conversation")
    
    print(f"✅ Added {len(conversations)} conversation examples")

def show_training_progress():
    """Show current training progress"""
    print("\n📊 Training Progress:")
    progress = training_interface.get_training_progress()
    
    print(f"  • Total conversations: {progress['total_conversations']}")
    print(f"  • Total examples: {progress['total_examples']}")
    print(f"  • Total knowledge items: {progress['total_knowledge']}")
    
    # Show suggestions
    suggestions = training_interface.suggest_training_areas()
    print(f"\n💡 Training suggestions:")
    for suggestion in suggestions:
        print(f"  • {suggestion}")
    
    # Show knowledge base stats
    kb_stats = knowledge_base.get_stats()
    print(f"\n📚 Knowledge Base:")
    print(f"  • Total items: {kb_stats['total_items']}")
    print(f"  • Categories: {', '.join(kb_stats['categories'])}")
    print(f"  • Vector DB available: {kb_stats['vector_db_available']}")

def main():
    """Main training setup function"""
    print("🎓 AI Assistant Training Setup")
    print("=" * 50)
    
    try:
        add_basic_training_examples()
        add_initial_knowledge()
        demonstrate_conversation_training()
        show_training_progress()
        
        print("\n" + "="*50)
        print("✅ Training setup complete!")
        print("\n📋 Next steps:")
        print("1. Start the AI assistant: python src/api/main.py")
        print("2. Open http://localhost:8000 in your browser")
        print("3. Start chatting and providing feedback")
        print("4. The AI will learn from your interactions")
        
        print("\n💬 Training Tips:")
        print("• Provide clear, helpful examples")
        print("• Give feedback on AI responses (1-5 stars)")
        print("• Add knowledge on topics you care about")
        print("• The AI learns from every interaction")
        
    except Exception as e:
        print(f"❌ Training setup failed: {e}")
        print("Make sure you've run setup.py first")

if __name__ == "__main__":
    main()
