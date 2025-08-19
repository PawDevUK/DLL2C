"""
Simple Web Server for AI Assistant
Handles imports gracefully and provides basic functionality
"""

import sys
import os
from pathlib import Path

# Set up paths
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))
sys.path.insert(0, str(project_root / "src"))
os.chdir(project_root)

# Basic imports
from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import uvicorn
import json
import logging
from datetime import datetime
from typing import List, Dict, Any, Optional

# Setup logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Initialize FastAPI app
app = FastAPI(
    title="Local AI Assistant",
    description="AI Assistant with training capabilities",
    version="1.0.0"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Data models
class ChatMessage(BaseModel):
    message: str
    user_id: Optional[str] = "default"

class TrainingExample(BaseModel):
    question: str
    answer: str
    category: Optional[str] = "general"

class ChatResponse(BaseModel):
    response: str
    timestamp: str
    sources: List[str] = []

# Try to import the training data manager
try:
    from training_data_manager import TrainingDataManager
    training_manager = TrainingDataManager()
    logger.info("✅ Training data manager loaded")
    training_system_available = True
except Exception as e:
    logger.warning(f"⚠️ Training data manager not available: {e}")
    training_system_available = False

# Simple AI response function (fallback) with trained knowledge
def generate_simple_response(message: str) -> str:
    """Generate a response using trained knowledge when full AI system isn't available"""
    message_lower = message.lower()
    
    # First try to find a match in the training database
    if training_system_available:
        try:
            # Try to find relevant training data
            import sqlite3
            db_path = "training_data.db"
            if os.path.exists(db_path):
                with sqlite3.connect(db_path) as conn:
                    cursor = conn.cursor()
                    
                    # Look for exact matches first
                    cursor.execute("""
                        SELECT content FROM trained_content 
                        WHERE content_type = 'example' 
                        AND LOWER(content) LIKE ?
                        LIMIT 1
                    """, (f'%{message_lower}%',))
                    
                    result = cursor.fetchone()
                    if result:
                        import json
                        try:
                            content_data = json.loads(result[0])
                            if 'answer' in content_data:
                                return content_data['answer']
                        except:
                            pass
        except Exception as e:
            logger.warning(f"Could not search training database: {e}")
    
    # Fallback to simple pattern matching with trained knowledge
    if "python" in message_lower:
        if "what is python" in message_lower or "about python" in message_lower:
            return "Python is a high-level, interpreted programming language created by Guido van Rossum in 1991. It's known for its simple, readable syntax and 'batteries included' philosophy. Python is dynamically typed, supports multiple programming paradigms (procedural, object-oriented, functional), and has a vast ecosystem of libraries. It's widely used in web development, data science, AI, automation, and scientific computing."
        
        elif "variable" in message_lower:
            return "In Python, you create variables by simply assigning values: `x = 5` (integer), `name = 'John'` (string), `pi = 3.14` (float), `is_active = True` (boolean). Python is dynamically typed, so you don't need to declare variable types explicitly."
        
        elif "list" in message_lower:
            return "Lists are ordered, mutable collections in Python: `fruits = ['apple', 'banana', 'orange']`. Common operations: `fruits.append('grape')` (add), `fruits[0]` (access), `fruits[1:3]` (slice), `len(fruits)` (length), `'apple' in fruits` (check membership), `fruits.remove('banana')` (remove), `fruits.sort()` (sort in place)."
        
        elif "function" in message_lower:
            return "Use the `def` keyword to create functions: ```python\ndef greet(name, age=25):\n    '''This function greets a person'''\n    return f'Hello {name}, you are {age} years old'\n\n# Call the function\nresult = greet('Alice', 30)\nprint(result)  # Hello Alice, you are 30 years old```"
        
        elif "class" in message_lower or "oop" in message_lower:
            return "Classes define blueprints for objects: ```python\nclass Person:\n    def __init__(self, name, age):\n        self.name = name\n        self.age = age\n    \n    def greet(self):\n        return f'Hi, I am {self.name}'\n\n# Create object\np = Person('Alice', 30)\nprint(p.greet())  # Hi, I am Alice```"
        
        elif "numpy" in message_lower:
            return "NumPy is for numerical computing with arrays: ```python\nimport numpy as np\n\narr = np.array([1, 2, 3, 4, 5])\nmatrix = np.array([[1, 2], [3, 4]])\nzeros = np.zeros((3, 3))\nones = np.ones((2, 4))\nresult = arr * 2  # Element-wise operations\nprint(arr.mean(), arr.sum(), arr.shape)```"
        
        elif "pandas" in message_lower:
            return "Pandas handles structured data: ```python\nimport pandas as pd\n\n# Create DataFrame\ndf = pd.DataFrame({'name': ['Alice', 'Bob'], 'age': [25, 30]})\n\n# Read CSV\ndf = pd.read_csv('data.csv')\n\n# Basic operations\nprint(df.head(), df.info(), df.describe())\nfiltered = df[df['age'] > 25]\ngrouped = df.groupby('category').mean()```"
        
        else:
            return "I have extensive Python knowledge! I can help with Python basics, data types, functions, classes, libraries like NumPy and Pandas, web development with Flask/FastAPI, and much more. What specific Python topic would you like to learn about?"
    
    elif "web" in message_lower or "html" in message_lower or "css" in message_lower or "javascript" in message_lower:
        if "html" in message_lower:
            return "HTML is the markup language for web pages: ```html\n<!DOCTYPE html>\n<html lang='en'>\n<head>\n    <meta charset='UTF-8'>\n    <title>My Page</title>\n</head>\n<body>\n    <h1>Welcome to My Site</h1>\n    <p>This is the main content.</p>\n</body>\n</html>```"
        
        elif "css" in message_lower:
            return "CSS styles HTML elements: ```css\nbody {\n    font-family: Arial, sans-serif;\n    margin: 0;\n    padding: 20px;\n    background-color: #f4f4f4;\n}\n\n.container {\n    max-width: 1200px;\n    margin: 0 auto;\n    background: white;\n    padding: 20px;\n    border-radius: 8px;\n}```"
        
        elif "javascript" in message_lower:
            return "JavaScript adds interactivity to web pages: ```javascript\ndocument.addEventListener('DOMContentLoaded', function() {\n    const button = document.getElementById('myButton');\n    button.addEventListener('click', function() {\n        alert('Button clicked!');\n    });\n});```"
        
        else:
            return "I can help with web development! I know HTML (structure), CSS (styling), JavaScript (interactivity), React (components), Node.js (server-side), and REST APIs. What web development topic interests you?"
    
    elif "data science" in message_lower or "machine learning" in message_lower or "ml" in message_lower:
        return "Data science combines statistics, mathematics, and computer science to extract insights from data. Key steps: 1) Data collection and cleaning, 2) Exploratory data analysis, 3) Feature engineering, 4) Model selection and training, 5) Evaluation and validation, 6) Deployment and monitoring. I can help with Python libraries like Pandas, NumPy, Matplotlib, and Scikit-learn!"
    
    elif "hello" in message_lower or "hi" in message_lower:
        return "Hello! I'm your local AI assistant with knowledge in Python programming, web development, and data science. I have been trained on 37+ topics across 25+ categories. Ask me about Python, web development, data science, or any programming questions!"
    
    elif "what are you" in message_lower or "who are you" in message_lower:
        return "I'm a local AI assistant with comprehensive training in programming and technology. I have knowledge about Python (basics to advanced), web development (HTML, CSS, JavaScript, React), data science and machine learning, and much more. I've been trained on 37+ examples across 25+ categories and I'm continuously learning from our conversations!"
    
    elif "what do you know" in message_lower or "what can you help" in message_lower:
        return "I have extensive knowledge in several areas:\n\n🐍 **Python**: Basics, advanced concepts, OOP, libraries (NumPy, Pandas, Flask, FastAPI)\n🌐 **Web Development**: HTML, CSS, JavaScript, React, Node.js, REST APIs\n📊 **Data Science**: Machine learning, data cleaning, visualization, statistics\n🛠️ **Programming**: Best practices, debugging, testing, design patterns\n\nI've been trained on 37+ examples across 25+ categories. What would you like to explore?"
    
    elif "help" in message_lower:
        return "I'm here to help! I have knowledge in:\n• Python programming (basics to advanced)\n• Web development (HTML, CSS, JavaScript, React)\n• Data science and machine learning\n• Programming best practices\n\nJust ask me specific questions like 'How do I create a Python function?' or 'What is machine learning?' and I'll provide detailed answers with examples!"
    
    else:
        # Try to provide a helpful response based on keywords
        if any(keyword in message_lower for keyword in ['how', 'what', 'why', 'when', 'where']):
            return f"I understand you're asking about: '{message}'. While I have extensive knowledge in Python, web development, and data science, I might need more context to give you the best answer. Could you be more specific? For example, ask about 'Python functions', 'web development', or 'machine learning' and I'll provide detailed explanations!"
        else:
            return f"Thanks for your message! I'm a trained AI assistant with knowledge in Python programming, web development, and data science. I've been trained on 37+ topics. Try asking me about specific programming concepts, and I'll provide detailed answers with code examples!"

# Try to import advanced AI components
try:
    from src.core.ai_model import LocalAIModel
    ai_model = LocalAIModel()
    logger.info("✅ Advanced AI model loaded")
    advanced_ai_available = True
except Exception as e:
    logger.warning(f"⚠️ Advanced AI not available: {e}")
    advanced_ai_available = False

# Routes
@app.get("/", response_class=HTMLResponse)
async def home():
    """Serve the main chat interface"""
    html_content = """
    <!DOCTYPE html>
    <html>
    <head>
        <title>AI Assistant - Training Interface</title>
        <style>
            body { font-family: Arial, sans-serif; max-width: 800px; margin: 0 auto; padding: 20px; }
            .chat-container { border: 1px solid #ddd; height: 400px; overflow-y: scroll; padding: 10px; margin: 10px 0; }
            .message { margin: 10px 0; padding: 10px; border-radius: 5px; line-height: 1.5; }
            .user { background-color: #e3f2fd; text-align: right; }
            .ai { background-color: #f5f5f5; }
            .input-container { display: flex; gap: 10px; }
            input[type="text"] { flex: 1; padding: 10px; border: 1px solid #ddd; border-radius: 5px; }
            button { padding: 10px 20px; background: #2196F3; color: white; border: none; border-radius: 5px; cursor: pointer; }
            button:hover { background: #1976D2; }
            .training-section { margin-top: 30px; padding: 20px; background: #f9f9f9; border-radius: 5px; }
            .status { padding: 10px; background: #e8f5e8; border-radius: 5px; margin: 10px 0; }
            
            /* Code styling */
            code { 
                background-color: #f1f1f1; 
                padding: 2px 4px; 
                border-radius: 3px; 
                font-family: 'Courier New', monospace; 
                font-size: 0.9em;
                color: #d63384;
            }
            
            pre {
                background-color: #2d3748;
                color: #e2e8f0;
                padding: 15px;
                border-radius: 8px;
                overflow-x: auto;
                margin: 10px 0;
                font-family: 'Courier New', monospace;
                font-size: 0.9em;
                line-height: 1.4;
                border-left: 4px solid #4299e1;
            }
            
            pre code {
                background: none;
                padding: 0;
                color: inherit;
                font-size: inherit;
            }
            
            /* Syntax highlighting */
            .keyword { color: #ff79c6; }
            .string { color: #f1fa8c; }
            .comment { color: #6272a4; font-style: italic; }
            .function { color: #8be9fd; }
            .number { color: #bd93f9; }
            
            /* Message content styling */
            .message-content {
                word-wrap: break-word;
                white-space: pre-wrap;
            }
            
            .message-content h4 {
                margin: 10px 0 5px 0;
                color: #333;
            }
            
            .message-content p {
                margin: 8px 0;
            }
            
            .message-content ul {
                margin: 8px 0;
                padding-left: 20px;
            }
            
            .message-content strong {
                color: #2c5aa0;
            }
        </style>
    </head>
    <body>
        <h1>🤖 AI Assistant - Training Interface</h1>
        
        <div class="status">
            <strong>Status:</strong> Training system active. Chat with me to help me learn!
            <br><strong>Tip:</strong> Run <code>python train.py</code> to add training examples.
        </div>

        <div class="chat-container" id="chatContainer">
            <div class="message ai">
                <strong>AI:</strong> Hello! I'm your AI assistant. I'm ready to learn from our conversation. Ask me anything!
            </div>
        </div>

        <div class="input-container">
            <input type="text" id="messageInput" placeholder="Type your message here..." onkeypress="handleKeyPress(event)">
            <button onclick="sendMessage()">Send</button>
        </div>

        <div class="training-section">
            <h3>📚 Smart Training System</h3>
            <div style="display: flex; gap: 20px; margin: 10px 0;">
                <button onclick="checkTrainingStatus()">📊 Check Status</button>
                <button onclick="viewTrainingFiles()">📁 View Files</button>
                <button onclick="runSmartTraining()">🧠 Run Smart Training</button>
            </div>
            <div id="trainingStatus" style="margin: 10px 0; padding: 10px; background: #f0f0f0; border-radius: 5px; display: none;"></div>
            
            <p><strong>Quick Training:</strong></p>
            <div>
                <input type="text" id="questionInput" placeholder="Training Question">
                <input type="text" id="answerInput" placeholder="Expected Answer">
                <button onclick="addTrainingExample()">Add Training Example</button>
            </div>
            <p><em>Or run: <code>python train.py --smart</code> for modular training</em></p>
        </div>

        <script>
            // Simple message formatting
            function formatMessage(message) {
                // Convert triple backtick code blocks
                message = message.replace(/```[\\w]*\\n?([\\s\\S]*?)```/g, function(match, code) {
                    return '<pre><code>' + escapeHtml(code.trim()) + '</code></pre>';
                });
                
                // Convert single backtick inline code
                message = message.replace(/`([^`]+)`/g, '<code>$1</code>');
                
                // Convert markdown formatting
                message = message.replace(/\\*\\*([^*]+)\\*\\*/g, '<strong>$1</strong>');
                message = message.replace(/\\*([^*]+)\\*/g, '<em>$1</em>');
                
                // Convert line breaks
                message = message.replace(/\\n/g, '<br>');
                
                return message;
            }
            
            function escapeHtml(text) {
                const div = document.createElement('div');
                div.textContent = text;
                return div.innerHTML;
            }
            
            function addMessage(sender, message) {
                console.log('Adding message:', sender, message); // Debug log
                const container = document.getElementById('chatContainer');
                const messageDiv = document.createElement('div');
                messageDiv.className = 'message ' + sender;
                
                const formattedMessage = formatMessage(message);
                messageDiv.innerHTML = '<strong>' + (sender === 'user' ? 'You' : 'AI') + ':</strong> <div class="message-content">' + formattedMessage + '</div>';
                
                container.appendChild(messageDiv);
                container.scrollTop = container.scrollHeight;
                
                // Apply basic syntax highlighting
                highlightCodeBlocks(messageDiv);
            }
            
            function highlightCodeBlocks(element) {
                const codeBlocks = element.querySelectorAll('pre code');
                codeBlocks.forEach(block => {
                    let code = block.innerHTML;
                    
                    // Basic Python syntax highlighting
                    code = code.replace(/\\b(def|class|if|else|elif|for|while|import|from|return|True|False|None)\\b/g, '<span class="keyword">$1</span>');
                    code = code.replace(/(["'])((?:\\\\.|(?!\\1)[^\\\\])*?)\\1/g, '<span class="string">$1$2$1</span>');
                    code = code.replace(/(#.*$)/gm, '<span class="comment">$1</span>');
                    code = code.replace(/\\b(\\d+\\.?\\d*)\\b/g, '<span class="number">$1</span>');
                    
                    block.innerHTML = code;
                });
            }

            async function sendMessage() {
                console.log('sendMessage called'); // Debug log
                const input = document.getElementById('messageInput');
                const message = input.value.trim();
                
                console.log('Message to send:', message); // Debug log
                
                if (!message) {
                    console.log('Empty message, returning'); // Debug log
                    return;
                }

                addMessage('user', message);
                input.value = '';

                try {
                    console.log('Sending request to /api/chat'); // Debug log
                    const response = await fetch('/api/chat', {
                        method: 'POST',
                        headers: { 'Content-Type': 'application/json' },
                        body: JSON.stringify({ message: message })
                    });
                    
                    console.log('Response received:', response.status); // Debug log
                    const data = await response.json();
                    console.log('Response data:', data); // Debug log
                    
                    addMessage('ai', data.response);
                } catch (error) {
                    console.error('Error in sendMessage:', error); // Debug log
                    addMessage('ai', 'Sorry, I encountered an error. Please try again.');
                }
            }

            async function addTrainingExample() {
                const question = document.getElementById('questionInput').value.trim();
                const answer = document.getElementById('answerInput').value.trim();
                
                if (!question || !answer) {
                    alert('Please enter both question and answer');
                    return;
                }

                try {
                    const response = await fetch('/api/train', {
                        method: 'POST',
                        headers: { 'Content-Type': 'application/json' },
                        body: JSON.stringify({ question: question, answer: answer })
                    });
                    const data = await response.json();
                    alert('Training example added successfully!');
                    document.getElementById('questionInput').value = '';
                    document.getElementById('answerInput').value = '';
                } catch (error) {
                    alert('Error adding training example');
                }
            }

            async function checkTrainingStatus() {
                const statusDiv = document.getElementById('trainingStatus');
                statusDiv.style.display = 'block';
                statusDiv.innerHTML = 'Loading training status...';

                try {
                    const response = await fetch('/api/stats');
                    const data = await response.json();
                    
                    let statusHtml = '<h4>📊 Training Statistics</h4>';
                    
                    if (data.status === 'modular_system') {
                        statusHtml += `
                            <p><strong>Total trained items:</strong> ${data.total_trained_items}</p>
                            <p><strong>Training files:</strong> ${data.training_files}</p>
                            <p><strong>New content available:</strong> ${data.new_content_available} items</p>
                            <p><strong>Recent sessions:</strong> ${data.recent_sessions}</p>
                            <details>
                                <summary>Categories (${Object.keys(data.categories).length})</summary>
                                <ul>
                                    ${Object.entries(data.categories).map(([cat, count]) => `<li>${cat}: ${count}</li>`).join('')}
                                </ul>
                            </details>
                        `;
                    } else {
                        statusHtml += `<p>Status: ${data.status}</p><p>Message: ${data.message || 'Basic system active'}</p>`;
                    }
                    
                    statusDiv.innerHTML = statusHtml;
                } catch (error) {
                    statusDiv.innerHTML = '<p style="color: red;">Error loading training status</p>';
                }
            }

            async function viewTrainingFiles() {
                const statusDiv = document.getElementById('trainingStatus');
                statusDiv.style.display = 'block';
                statusDiv.innerHTML = 'Loading training files...';

                try {
                    const response = await fetch('/api/training-files');
                    const data = await response.json();
                    
                    if (data.status === 'success') {
                        let filesHtml = '<h4>📁 Training Data Files</h4>';
                        filesHtml += `<p>Found ${data.total_files} training files:</p><ul>`;
                        
                        data.files.forEach(file => {
                            filesHtml += `
                                <li>
                                    <strong>${file.filename}</strong>
                                    <br>📊 Untrained items: ${file.untrained_items}
                                    <br>📋 Arrays: ${file.arrays.join(', ')}
                                </li>
                            `;
                        });
                        
                        filesHtml += '</ul>';
                        statusDiv.innerHTML = filesHtml;
                    } else {
                        statusDiv.innerHTML = `<p style="color: orange;">Training files not available: ${data.message}</p>`;
                    }
                } catch (error) {
                    statusDiv.innerHTML = '<p style="color: red;">Error loading training files</p>';
                }
            }

            async function runSmartTraining() {
                const statusDiv = document.getElementById('trainingStatus');
                statusDiv.style.display = 'block';
                statusDiv.innerHTML = '🧠 Running smart training...';

                try {
                    const response = await fetch('/api/run-training', { method: 'POST' });
                    const data = await response.json();
                    
                    let resultHtml = '<h4>🚀 Training Results</h4>';
                    
                    if (data.status === 'success') {
                        resultHtml += `
                            <p style="color: green;"><strong>✅ Training completed!</strong></p>
                            <p>📊 Items processed: ${data.trained_items}</p>
                            <p>📁 Files processed: ${data.files_processed.join(', ')}</p>
                            <p>💡 <em>Note: This is a simulation. Run <code>python train.py --smart</code> for actual training.</em></p>
                        `;
                    } else if (data.status === 'up_to_date') {
                        resultHtml += `<p style="color: blue;">✅ ${data.message}</p>`;
                    } else {
                        resultHtml += `<p style="color: orange;">⚠️ ${data.message}</p>`;
                    }
                    
                    statusDiv.innerHTML = resultHtml;
                } catch (error) {
                    statusDiv.innerHTML = '<p style="color: red;">Error running training</p>';
                }
            }

            function handleKeyPress(event) {
                if (event.key === 'Enter') {
                    sendMessage();
                }
            }
        </script>
    </body>
    </html>
    """
    return html_content

@app.post("/api/chat", response_model=ChatResponse)
async def chat(message: ChatMessage):
    """Handle chat messages"""
    try:
        if advanced_ai_available:
            # Use the advanced AI model
            response = await ai_model.generate_response(
                prompt=message.message,
                context={"user_id": message.user_id}
            )
            ai_response = response.get("content", "I'm processing your message...")
        else:
            # Use simple fallback response
            ai_response = generate_simple_response(message.message)
        
        # Record conversation for training (if system available)
        try:
            from src.core.training import training_interface
            training_interface.record_conversation(
                user_input=message.message,
                assistant_response=ai_response
            )
            logger.info("Conversation recorded for training")
        except Exception as e:
            logger.warning(f"Could not record conversation: {e}")
        
        return ChatResponse(
            response=ai_response,
            timestamp=datetime.now().isoformat(),
            sources=[]
        )
    
    except Exception as e:
        logger.error(f"Chat error: {e}")
        return ChatResponse(
            response="I'm having trouble processing your message. Please try again or check if I need more training!",
            timestamp=datetime.now().isoformat(),
            sources=[]
        )

@app.post("/api/train")
async def add_training_example(example: TrainingExample):
    """Add a training example"""
    try:
        # Try to use the full training system
        from src.core.training import training_interface
        training_interface.provide_example(
            user_question=example.question,
            expected_answer=example.answer,
            tags=[example.category] if example.category else []
        )
        logger.info(f"Training example added: {example.question[:50]}...")
        
        return {"status": "success", "message": "Training example added successfully"}
    
    except Exception as e:
        # Fallback to simple storage
        logger.warning(f"Full training system not available, using simple storage: {e}")
        
        # Simple database storage
        import sqlite3
        os.makedirs("data/training", exist_ok=True)
        db_path = "data/training/simple_training.db"
        
        with sqlite3.connect(db_path) as conn:
            conn.execute("""
                CREATE TABLE IF NOT EXISTS training_data (
                    id INTEGER PRIMARY KEY,
                    question TEXT,
                    answer TEXT,
                    category TEXT,
                    timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
                )
            """)
            conn.execute(
                "INSERT INTO training_data (question, answer, category) VALUES (?, ?, ?)",
                (example.question, example.answer, example.category)
            )
        
        return {"status": "success", "message": "Training example added to simple storage"}

@app.get("/api/status")
async def get_status():
    """Get system status"""
    return {
        "status": "running",
        "advanced_ai": advanced_ai_available,
        "timestamp": datetime.now().isoformat(),
        "message": "AI Assistant is running. Use the chat interface or 'python train.py' for training."
    }

@app.get("/api/stats")
async def get_training_stats():
    """Get training statistics"""
    try:
        # Try the modular training system first
        if training_system_available:
            stats = training_manager.get_training_stats()
            untrained = training_manager.load_all_untrained_content()
            
            # Calculate new content available
            new_content_count = sum(
                len(items) for file_content in untrained.values() 
                for items in file_content.values()
            )
            
            return {
                "status": "modular_system",
                "total_trained_items": stats['total_trained_items'],
                "categories": stats['by_category'],
                "recent_sessions": stats['recent_sessions'],
                "new_content_available": new_content_count,
                "training_files": len(training_manager.get_all_training_files())
            }
        
        # Fallback to basic training system
        from src.core.training import training_interface
        stats = training_interface.get_training_progress()
        return stats
    except Exception:
        # Fallback to simple stats
        try:
            import sqlite3
            db_path = "data/training/simple_training.db"
            if os.path.exists(db_path):
                with sqlite3.connect(db_path) as conn:
                    count = conn.execute("SELECT COUNT(*) FROM training_data").fetchone()[0]
                return {"simple_training_examples": count, "status": "basic_system"}
            else:
                return {"message": "No training data yet", "status": "empty"}
        except Exception:
            return {"message": "Training system initializing", "status": "initializing"}

@app.get("/api/training-files")
async def get_training_files():
    """Get information about available training data files"""
    if not training_system_available:
        return {"message": "Training data manager not available", "status": "unavailable"}
    
    try:
        files = training_manager.get_all_training_files()
        file_info = []
        
        for file_path in files:
            filename = os.path.basename(file_path)
            content = training_manager.load_training_data_from_file(file_path)
            
            total_items = sum(len(items) for items in content.values())
            
            file_info.append({
                "filename": filename,
                "path": file_path,
                "untrained_items": total_items,
                "arrays": list(content.keys())
            })
        
        return {
            "status": "success",
            "files": file_info,
            "total_files": len(files)
        }
    
    except Exception as e:
        return {"message": f"Error loading training files: {e}", "status": "error"}

@app.post("/api/run-training")
async def run_modular_training():
    """Trigger modular training from the web interface"""
    if not training_system_available:
        return {"message": "Training data manager not available", "status": "unavailable"}
    
    try:
        # Check for new content
        untrained_content = training_manager.load_all_untrained_content()
        
        if not untrained_content:
            return {
                "status": "up_to_date",
                "message": "All training data is current. No new content to train.",
                "trained_items": 0
            }
        
        # Count total new items
        total_new = sum(
            len(items) for file_content in untrained_content.values() 
            for items in file_content.values()
        )
        
        # Simulate training (in a real system, you'd call the actual training here)
        # For now, just mark the content as "processed"
        import time
        time.sleep(1)  # Simulate processing time
        
        return {
            "status": "success",
            "message": f"Would train {total_new} new items from {len(untrained_content)} files",
            "trained_items": total_new,
            "files_processed": list(untrained_content.keys())
        }
        
    except Exception as e:
        return {"message": f"Training error: {e}", "status": "error"}

if __name__ == "__main__":
    print("🤖 Starting AI Assistant Web Server...")
    print("📍 Web interface will be available at: http://localhost:8000")
    print("💡 Features:")
    print("   - Chat interface for conversations")
    print("   - Training interface for adding examples")
    print("   - Automatic conversation recording")
    print("   - API endpoints for integration")
    print("\n🚀 Starting server...")
    
    try:
        uvicorn.run(app, host="0.0.0.0", port=8000, log_level="info")
    except Exception as e:
        print(f"❌ Server error: {e}")
        print("💡 Try running: python train.py first to set up training data")
