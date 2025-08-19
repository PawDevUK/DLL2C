# 🚀 Quick Start Guide

## Prerequisites

1. **Python 3.8+** installed on your system
2. **Git** (optional, for cloning)
3. **10GB+ free disk space** (for models and data)

## Installation

### Option 1: Automatic Setup (Recommended)

```bash
# 1. Navigate to the project directory
cd "c:\Users\Pawel\Desktop\Projects\AI"

# 2. Run the setup script (this will create virtual environment and install dependencies)
python setup.py

# 3. Activate the virtual environment
# Windows:
venv\Scripts\activate
# Linux/Mac:
source venv/bin/activate

# 4. Add initial training data
python examples/train_ai.py

# 5. Start the AI assistant
python src/api/main.py
```

### Option 2: Manual Setup

```bash
# 1. Create virtual environment
python -m venv venv

# 2. Activate virtual environment
# Windows:
venv\Scripts\activate
# Linux/Mac:
source venv/bin/activate

# 3. Install dependencies
pip install -r requirements.txt

# 4. Copy configuration
copy config\.env.example config\.env

# 5. Create directories
mkdir data\models data\training data\knowledge src\web\static src\web\templates

# 6. Start the assistant
python src/api/main.py
```

## First Run

1. **Open your browser** to `http://localhost:8000`
2. **Start chatting** with your AI assistant
3. **Try these commands:**
   - "Hello, what can you do?"
   - "Search the web for Python tutorials"
   - "Get latest news"
   - "What is machine learning?"

## Training Your AI

### Method 1: Through Web Interface
- Chat with the AI and provide feedback
- Use the feedback system (stars/ratings)
- The AI learns from every interaction

### Method 2: Direct Training (Advanced)
```python
from src.core.training import training_interface

# Add a training example
training_interface.provide_example(
    user_question="What is Python?",
    expected_answer="Python is a programming language...",
    tags=["programming", "python"]
)

# Add knowledge
from src.core.knowledge_base import knowledge_base
knowledge_base.add_knowledge(
    title="Important Topic",
    content="Detailed information about the topic...",
    category="education"
)
```

## Installing Local Models (Optional)

### Ollama (Recommended)
1. Download from https://ollama.ai
2. Install and start Ollama
3. Pull a model: `ollama pull llama2`
4. Update `config/.env`: `DEFAULT_MODEL=ollama:llama2`

### Hugging Face Models
1. Ensure you have enough RAM/VRAM
2. Update `config/.env`: `DEFAULT_MODEL=microsoft/DialoGPT-medium`
3. The model will download automatically on first use

## Configuration Options

Edit `config/.env` to customize:

```env
# Model Settings
DEFAULT_MODEL=ollama:llama2
MODEL_TEMPERATURE=0.7
MAX_TOKENS=2048

# API Settings  
API_HOST=localhost
API_PORT=8000

# Updates
UPDATE_INTERVAL_MINUTES=60

# Optional API Keys
OPENAI_API_KEY=your_key_here
NEWS_API_KEY=your_key_here
```

## Features Overview

### 🤖 AI Chat
- Local model support (Ollama, Hugging Face)
- Context-aware conversations
- Fallback to API models (OpenAI, Anthropic)

### 🎓 Training System
- Learn from conversations
- Training examples and feedback
- Knowledge base integration

### 🌐 Internet Access
- Real-time web search
- News feed monitoring
- Web content scraping
- Weather information

### 📚 Knowledge Base
- Vector database for semantic search
- Category organization
- Importance scoring
- Automatic updates

### 🔄 Real-time Updates
- Hourly news updates
- Background information gathering
- System health monitoring
- Custom update schedules

## Troubleshooting

### Common Issues

**"Model failed to load"**
- Check if Ollama is running (for Ollama models)
- Ensure sufficient RAM/VRAM
- Try a smaller model first

**"Import errors"**
- Activate virtual environment: `venv\Scripts\activate`
- Install missing packages: `pip install [package-name]`

**"No internet access"**
- Check firewall settings
- Some features require internet connectivity
- Proxy configuration may be needed

**"Port already in use"**
- Change port in `config/.env`: `API_PORT=8001`
- Or stop other services using port 8000

### Performance Tips

1. **For better performance:**
   - Use Ollama with smaller models (7B parameters)
   - Enable GPU acceleration if available
   - Increase system RAM

2. **For limited resources:**
   - Use API-based models (OpenAI/Anthropic)
   - Reduce `MAX_TOKENS` in config
   - Disable real-time updates

## Advanced Usage

### API Endpoints

The assistant provides REST API endpoints:

```bash
# Chat
curl -X POST "http://localhost:8000/api/chat" \
  -H "Content-Type: application/json" \
  -d '{"message": "Hello", "use_internet": true}'

# Search
curl -X POST "http://localhost:8000/api/search" \
  -H "Content-Type: application/json" \
  -d '{"query": "Python tutorials", "search_type": "web"}'

# Add knowledge
curl -X POST "http://localhost:8000/api/knowledge" \
  -H "Content-Type: application/json" \
  -d '{"title": "Test", "content": "Content", "category": "test"}'
```

### WebSocket Connection

Connect to `ws://localhost:8000/ws` for real-time communication:

```javascript
const ws = new WebSocket('ws://localhost:8000/ws');
ws.send(JSON.stringify({type: 'chat', message: 'Hello!'}));
```

## Next Steps

1. **Customize** the AI by adding domain-specific knowledge
2. **Train** with examples relevant to your use case  
3. **Configure** news sources and update intervals
4. **Extend** functionality by modifying the source code
5. **Deploy** to a server for remote access

## Need Help?

- Check the logs for error messages
- Review the configuration settings
- Try the example scripts in the `examples/` directory
- Make sure all dependencies are properly installed

Happy AI training! 🎉
