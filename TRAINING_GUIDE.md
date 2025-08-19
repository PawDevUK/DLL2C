# 🎓 AI Training Guide - How to Train Your System

## Overview
Your AI system has multiple training methods built-in. Here's how to use each one:

---

## 🚀 Method 1: Quick Training Script (Easiest) ✅

### Run the Training Script
```bash
C:/Users/Pawel/Desktop/Projects/AI/venv/Scripts/python.exe train.py
```

**What it does:**
- ✅ **WORKING NOW** - Successfully adds training examples
- Creates SQLite database with training data
- Provides interactive training mode
- Shows comprehensive progress statistics

**Options:**
1. **Pre-built Examples** - Adds 5 basic training examples about AI capabilities
2. **Interactive Mode** - Add your own question-answer pairs
3. **Both** - Runs pre-built examples then interactive mode

**✅ Latest Test Results:**
- Added 5 training examples successfully
- Created 2 knowledge snippets
- Database created at: `data/training/training_data.db`

---

## 🌐 Method 2: Web Interface Training (Most User-Friendly) ✅

### Start the Web Server
```bash
C:/Users/Pawel/Desktop/Projects/AI/venv/Scripts/python.exe simple_server.py
```

### Then open: <http://localhost:8000>

**✅ NOW WORKING - Features Available:**
1. **Chat Interface** - Chat with the AI and every conversation is recorded
2. **Training Panel** - Add question-answer pairs directly in the browser  
3. **Automatic Learning** - All interactions help improve the AI
4. **Real-time Feedback** - See immediate responses and training progress

**Web Interface Sections:**
- **Chat Area**: Interactive conversation with the AI
- **Training Section**: Add custom question-answer examples
- **Status Display**: Shows current system status and training tips

---

## 🔧 Method 3: Direct API Training (Advanced)

### Using Python Code
```python
import sys
sys.path.append('src')

from src.core.training import AssistantTrainingInterface

# Create trainer
trainer = AssistantTrainingInterface()
trainer.start_training_session("my_training", "Custom Training")

# Add question-answer examples
trainer.provide_example(
    user_question="What is machine learning?",
    expected_answer="Machine learning is AI that learns from data...",
    tags=["ai", "ml", "education"]
)

# Add knowledge snippets  
trainer.provide_knowledge(
    title="Python Basics",
    content="Python is a programming language known for simplicity...",
    category="programming",
    importance=3
)

# Check progress
progress = trainer.get_training_progress()
print(f"Training examples: {progress['total_examples']}")
```

---

## 📊 Method 4: Database Training (Expert)

### Direct Database Access
Your training data is stored in SQLite databases:

- **Training Examples**: `data/training/training_data.db`
- **Conversations**: Same database, conversations table
- **Knowledge**: Same database, knowledge_snippets table

### Database Schema:
```sql
-- Training examples
CREATE TABLE training_examples (
    id INTEGER PRIMARY KEY,
    input_text TEXT NOT NULL,
    expected_output TEXT NOT NULL,
    example_type TEXT NOT NULL,
    difficulty_level INTEGER DEFAULT 1,
    tags TEXT,
    created_by TEXT
);

-- Conversations (automatic from chat)
CREATE TABLE conversations (
    id INTEGER PRIMARY KEY,
    user_input TEXT NOT NULL,
    assistant_response TEXT NOT NULL,
    feedback_score INTEGER,
    timestamp DATETIME
);

-- Knowledge snippets
CREATE TABLE knowledge_snippets (
    id INTEGER PRIMARY KEY,
    title TEXT NOT NULL,
    content TEXT NOT NULL,
    category TEXT,
    importance_score INTEGER DEFAULT 1
);
```

---

## 🎯 Training Strategies

### 1. **Basic Setup Training** (Start here)
```bash
python train.py
# Choose option 1 to add basic examples
```

### 2. **Conversational Training** (Most natural)
```bash
python start.py
# Chat with the AI and rate responses
```

### 3. **Domain-Specific Training** (Specialized knowledge)
```python
# Add examples for specific topics
trainer.provide_example(
    "How do I deploy a web app?",
    "To deploy a web app, you can use platforms like Heroku, AWS, or Vercel...",
    tags=["deployment", "web", "hosting"]
)
```

### 4. **Feedback-Based Training** (Continuous improvement)
```python
# Rate previous conversations
trainer.provide_feedback(conversation_id=123, score=5, notes="Perfect answer")
```

---

## 📈 Monitoring Training Progress

### Check Training Statistics
```bash
python -c "
import sys; sys.path.append('src')
from src.core.training import AssistantTrainingInterface
trainer = AssistantTrainingInterface()
stats = trainer.get_training_progress()
print('Training Examples:', stats['total_examples'])
print('Conversations:', stats['total_conversations'])
print('Knowledge Items:', stats['total_knowledge'])
"
```

### View Training Suggestions
```python
suggestions = trainer.suggest_training_areas()
for suggestion in suggestions:
    print(f"💡 {suggestion}")
```

---

## 🔄 Continuous Learning Setup

### For Non-Stop Learning:
1. **Enable automatic conversation recording**
2. **Set up feedback collection**
3. **Schedule regular training updates**
4. **Monitor performance metrics**

### Example Continuous Learning:
```python
# This would run in the background
class ContinuousLearner:
    def __init__(self):
        self.trainer = AssistantTrainingInterface()
    
    def learn_from_conversation(self, user_input, ai_response, user_feedback=None):
        # Record every conversation
        conv_id = self.trainer.record_conversation(user_input, ai_response)
        
        # Add feedback if provided
        if user_feedback:
            self.trainer.provide_feedback(conv_id, user_feedback['score'], user_feedback['notes'])
        
        # Learn from high-quality interactions
        if user_feedback and user_feedback['score'] >= 4:
            self.trainer.provide_example(user_input, ai_response, tags=["verified", "high_quality"])
```

---

## 🎯 Training Best Practices

### 1. **Start Simple**
- Begin with basic Q&A examples
- Add fundamental knowledge about the AI's capabilities
- Test with simple conversations

### 2. **Use Quality Examples**
- Provide clear, accurate answers
- Include relevant context
- Use appropriate tags for categorization

### 3. **Regular Feedback**
- Rate AI responses (1-5 scale)
- Provide specific improvement notes
- Correct inaccurate information immediately

### 4. **Diverse Training Data**
- Mix different question types
- Cover various topics and domains
- Include edge cases and error handling

### 5. **Monitor Progress**
- Check training statistics regularly
- Review recent conversations
- Identify knowledge gaps

---

## 🚀 Next Steps

### Immediate Actions:
1. **Run basic training**: `python train.py`
2. **Test the AI**: `python start.py`
3. **Chat and provide feedback** through web interface
4. **Add domain-specific knowledge** for your use case

### Advanced Actions:
1. **Set up continuous learning loops**
2. **Integrate with real-time data sources**
3. **Implement automated quality scoring**
4. **Create specialized training datasets**

---

## 🛠️ Troubleshooting

### Common Issues:
- **Import errors**: Use `python train.py` (includes fallback)
- **Database not found**: Training script creates it automatically
- **Web interface not starting**: Check if port 8000 is available
- **Models not loading**: Install Ollama or configure API keys

### Getting Help:
1. Check training statistics to see if data is being saved
2. Test with simple examples first
3. Use the fallback training system if full system fails
4. Review logs in the terminal for error messages

---

**🎯 Goal**: Create a continuously learning AI that improves with every interaction!
