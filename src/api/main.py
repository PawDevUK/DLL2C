from fastapi import FastAPI, HTTPException, WebSocket, WebSocketDisconnect, BackgroundTasks
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Dict, Any, Optional
import uvicorn
import json
import logging
from datetime import datetime
import asyncio
from pathlib import Path

# Import our modules
from config.settings import settings
from src.core.ai_model import ai_model
from src.core.training import training_interface
from src.core.knowledge_base import knowledge_base
from src.internet.web_scraper import web_scraper, rss_reader, api_client
from src.internet.realtime_updater import realtime_updater

# Setup logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Initialize FastAPI app
app = FastAPI(
    title="Local AI Assistant",
    description="AI Assistant with training capabilities, internet access, and real-time information",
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

# Static files and templates
static_dir = Path(__file__).parent.parent / "web" / "static"
templates_dir = Path(__file__).parent.parent / "web" / "templates"

static_dir.mkdir(parents=True, exist_ok=True)
templates_dir.mkdir(parents=True, exist_ok=True)

app.mount("/static", StaticFiles(directory=str(static_dir)), name="static")
templates = Jinja2Templates(directory=str(templates_dir))

# Pydantic models
class ChatMessage(BaseModel):
    message: str
    context: Optional[Dict] = None
    use_internet: bool = True
    max_results: int = 5

class TrainingExample(BaseModel):
    user_input: str
    expected_output: str
    example_type: str = "qa"
    difficulty: int = 1
    tags: Optional[List[str]] = None

class KnowledgeItem(BaseModel):
    title: str
    content: str
    category: Optional[str] = None
    source_url: Optional[str] = None
    importance_score: int = 1
    metadata: Optional[Dict] = None

class SearchQuery(BaseModel):
    query: str
    num_results: int = 5
    search_type: str = "web"  # web, news, knowledge

class FeedbackData(BaseModel):
    conversation_id: int
    score: int
    notes: Optional[str] = None

# WebSocket connection manager
class ConnectionManager:
    def __init__(self):
        self.active_connections: List[WebSocket] = []

    async def connect(self, websocket: WebSocket):
        await websocket.accept()
        self.active_connections.append(websocket)
        logger.info(f"WebSocket connected. Total connections: {len(self.active_connections)}")

    def disconnect(self, websocket: WebSocket):
        self.active_connections.remove(websocket)
        logger.info(f"WebSocket disconnected. Total connections: {len(self.active_connections)}")

    async def send_personal_message(self, message: str, websocket: WebSocket):
        await websocket.send_text(message)

    async def broadcast(self, message: str):
        for connection in self.active_connections:
            try:
                await connection.send_text(message)
            except:
                # Connection might be closed
                pass

manager = ConnectionManager()

# Startup and shutdown events
@app.on_event("startup")
async def startup_event():
    """Initialize services on startup"""
    logger.info("Starting Local AI Assistant...")
    
    # Load AI model
    if not ai_model.is_loaded():
        logger.info("Loading AI model...")
        success = ai_model.load_model()
        if success:
            logger.info("AI model loaded successfully")
        else:
            logger.warning("Failed to load AI model")
    
    # Start real-time updater
    realtime_updater.start()
    
    # Add update callbacks
    def on_news_update(data):
        asyncio.create_task(manager.broadcast(json.dumps({
            "type": "news_update",
            "data": data
        })))
    
    def on_health_check(data):
        asyncio.create_task(manager.broadcast(json.dumps({
            "type": "health_check",
            "data": data
        })))
    
    realtime_updater.add_callback("news_update", on_news_update)
    realtime_updater.add_callback("health_check", on_health_check)
    
    logger.info("Local AI Assistant started successfully")

@app.on_event("shutdown")
async def shutdown_event():
    """Cleanup on shutdown"""
    logger.info("Shutting down Local AI Assistant...")
    realtime_updater.stop()
    web_scraper.close()
    logger.info("Local AI Assistant shut down")

# Main web interface
@app.get("/", response_class=HTMLResponse)
async def home():
    """Serve the main web interface"""
    html_content = """
    <!DOCTYPE html>
    <html>
    <head>
        <title>Local AI Assistant</title>
        <meta charset="utf-8">
        <meta name="viewport" content="width=device-width, initial-scale=1">
        <style>
            body { font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif; margin: 0; padding: 20px; background: #f5f5f5; }
            .container { max-width: 1200px; margin: 0 auto; background: white; padding: 20px; border-radius: 8px; box-shadow: 0 2px 10px rgba(0,0,0,0.1); }
            .header { text-align: center; margin-bottom: 30px; }
            .chat-container { border: 1px solid #ddd; border-radius: 8px; height: 400px; overflow-y: auto; padding: 20px; margin-bottom: 20px; background: #fafafa; }
            .input-container { display: flex; gap: 10px; margin-bottom: 20px; }
            input[type="text"] { flex: 1; padding: 12px; border: 1px solid #ddd; border-radius: 4px; font-size: 16px; }
            button { padding: 12px 24px; background: #007bff; color: white; border: none; border-radius: 4px; cursor: pointer; font-size: 16px; }
            button:hover { background: #0056b3; }
            .message { margin: 10px 0; padding: 10px; border-radius: 8px; }
            .user-message { background: #007bff; color: white; margin-left: 20%; }
            .ai-message { background: #e9ecef; margin-right: 20%; }
            .stats { display: grid; grid-template-columns: repeat(auto-fit, minmax(200px, 1fr)); gap: 15px; margin-top: 20px; }
            .stat-card { background: #f8f9fa; padding: 15px; border-radius: 8px; text-align: center; }
            .status { position: fixed; top: 10px; right: 10px; padding: 8px 16px; border-radius: 4px; color: white; }
            .status.online { background: #28a745; }
            .status.offline { background: #dc3545; }
        </style>
    </head>
    <body>
        <div class="status" id="status">Connecting...</div>
        <div class="container">
            <div class="header">
                <h1>🤖 Local AI Assistant</h1>
                <p>AI Assistant with Training, Internet Access & Real-time Information</p>
            </div>
            
            <div class="chat-container" id="chat"></div>
            
            <div class="input-container">
                <input type="text" id="messageInput" placeholder="Ask me anything..." onkeypress="handleKeyPress(event)">
                <button onclick="sendMessage()">Send</button>
                <button onclick="searchWeb()">Web Search</button>
                <button onclick="getNews()">Latest News</button>
            </div>
            
            <div class="stats" id="stats">
                <div class="stat-card">
                    <h3>System Status</h3>
                    <p id="systemStatus">Loading...</p>
                </div>
                <div class="stat-card">
                    <h3>Knowledge Base</h3>
                    <p id="knowledgeStats">Loading...</p>
                </div>
                <div class="stat-card">
                    <h3>Model Info</h3>
                    <p id="modelInfo">Loading...</p>
                </div>
                <div class="stat-card">
                    <h3>Training Data</h3>
                    <p id="trainingStats">Loading...</p>
                </div>
            </div>
        </div>

        <script>
            let ws = null;
            
            function connectWebSocket() {
                const protocol = window.location.protocol === 'https:' ? 'wss:' : 'ws:';
                ws = new WebSocket(`${protocol}//${window.location.host}/ws`);
                
                ws.onopen = function(event) {
                    document.getElementById('status').textContent = 'Online';
                    document.getElementById('status').className = 'status online';
                };
                
                ws.onmessage = function(event) {
                    const data = JSON.parse(event.data);
                    if (data.type === 'chat_response') {
                        addMessage(data.message, 'ai-message');
                    } else if (data.type === 'news_update') {
                        addMessage(`📰 News Update: ${data.data.new_items} new items added`, 'ai-message');
                    }
                };
                
                ws.onclose = function(event) {
                    document.getElementById('status').textContent = 'Offline';
                    document.getElementById('status').className = 'status offline';
                    setTimeout(connectWebSocket, 3000);
                };
                
                ws.onerror = function(error) {
                    console.error('WebSocket error:', error);
                };
            }
            
            function sendMessage() {
                const input = document.getElementById('messageInput');
                const message = input.value.trim();
                if (message && ws && ws.readyState === WebSocket.OPEN) {
                    addMessage(message, 'user-message');
                    ws.send(JSON.stringify({type: 'chat', message: message}));
                    input.value = '';
                }
            }
            
            function searchWeb() {
                const input = document.getElementById('messageInput');
                const query = input.value.trim();
                if (query) {
                    addMessage(`🔍 Searching web for: ${query}`, 'user-message');
                    if (ws && ws.readyState === WebSocket.OPEN) {
                        ws.send(JSON.stringify({type: 'web_search', message: query}));
                    }
                    input.value = '';
                }
            }
            
            function getNews() {
                addMessage('📰 Getting latest news...', 'user-message');
                if (ws && ws.readyState === WebSocket.OPEN) {
                    ws.send(JSON.stringify({type: 'get_news'}));
                }
            }
            
            function addMessage(message, className) {
                const chat = document.getElementById('chat');
                const messageDiv = document.createElement('div');
                messageDiv.className = `message ${className}`;
                messageDiv.textContent = message;
                chat.appendChild(messageDiv);
                chat.scrollTop = chat.scrollHeight;
            }
            
            function handleKeyPress(event) {
                if (event.key === 'Enter') {
                    sendMessage();
                }
            }
            
            async function loadStats() {
                try {
                    const response = await fetch('/api/status');
                    const status = await response.json();
                    
                    document.getElementById('systemStatus').textContent = 
                        `${status.system_status} (Uptime: ${status.uptime})`;
                    document.getElementById('knowledgeStats').textContent = 
                        `${status.knowledge_base.total_items} items`;
                    document.getElementById('modelInfo').textContent = 
                        `${status.ai_model.name} (${status.ai_model.type})`;
                    document.getElementById('trainingStats').textContent = 
                        `${status.training.total_conversations} conversations`;
                } catch (error) {
                    console.error('Failed to load stats:', error);
                }
            }
            
            // Initialize
            connectWebSocket();
            loadStats();
            setInterval(loadStats, 30000); // Update stats every 30 seconds
        </script>
    </body>
    </html>
    """
    return HTMLResponse(content=html_content)

# WebSocket endpoint
@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    await manager.connect(websocket)
    try:
        while True:
            data = await websocket.receive_text()
            message_data = json.loads(data)
            
            if message_data["type"] == "chat":
                # Process chat message
                response = await process_chat_message(message_data["message"])
                await manager.send_personal_message(
                    json.dumps({"type": "chat_response", "message": response}),
                    websocket
                )
            elif message_data["type"] == "web_search":
                # Process web search
                response = await process_web_search(message_data["message"])
                await manager.send_personal_message(
                    json.dumps({"type": "chat_response", "message": response}),
                    websocket
                )
            elif message_data["type"] == "get_news":
                # Get latest news
                response = await process_news_request()
                await manager.send_personal_message(
                    json.dumps({"type": "chat_response", "message": response}),
                    websocket
                )
                
    except WebSocketDisconnect:
        manager.disconnect(websocket)

# API endpoints
@app.post("/api/chat")
async def chat_endpoint(message: ChatMessage):
    """Chat with the AI assistant"""
    try:
        # Search knowledge base for relevant context
        context_items = []
        if message.use_internet:
            kb_results = knowledge_base.search_knowledge(message.message, limit=3)
            context_items.extend(kb_results)
        
        # Get AI response
        context_for_ai = [
            {"question": item.get("title", ""), "answer": item.get("content", "")}
            for item in context_items
        ]
        
        ai_response = ai_model.generate_response(message.message, context_for_ai)
        
        # Record conversation for training
        conversation_id = training_interface.record_conversation(
            user_input=message.message,
            assistant_response=ai_response,
            context={"knowledge_items": len(context_items)}
        )
        
        return {
            "response": ai_response,
            "conversation_id": conversation_id,
            "context_items_used": len(context_items),
            "sources": [item.get("source_url", "") for item in context_items if item.get("source_url")]
        }
        
    except Exception as e:
        logger.error(f"Chat endpoint error: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/search")
async def search_endpoint(query: SearchQuery):
    """Search for information"""
    try:
        results = []
        
        if query.search_type == "knowledge":
            # Search knowledge base
            kb_results = knowledge_base.search_knowledge(query.query, limit=query.num_results)
            results = kb_results
            
        elif query.search_type == "web":
            # Search web
            web_results = web_scraper.search_web(query.query, num_results=query.num_results)
            results = web_results
            
        elif query.search_type == "news":
            # Search news
            news_results = rss_reader.get_latest_news(limit_per_feed=query.num_results)
            results = news_results
        
        return {
            "query": query.query,
            "search_type": query.search_type,
            "results": results,
            "count": len(results)
        }
        
    except Exception as e:
        logger.error(f"Search endpoint error: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/training/example")
async def add_training_example(example: TrainingExample):
    """Add a training example"""
    try:
        example_id = training_interface.provide_example(
            user_question=example.user_input,
            expected_answer=example.expected_output,
            example_type=example.example_type,
            difficulty=example.difficulty,
            tags=example.tags
        )
        
        return {
            "success": True,
            "example_id": example_id,
            "message": "Training example added successfully"
        }
        
    except Exception as e:
        logger.error(f"Training example error: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/knowledge")
async def add_knowledge(item: KnowledgeItem):
    """Add knowledge to the knowledge base"""
    try:
        knowledge_id = knowledge_base.add_knowledge(
            title=item.title,
            content=item.content,
            category=item.category,
            source_url=item.source_url,
            importance_score=item.importance_score,
            metadata=item.metadata
        )
        
        return {
            "success": True,
            "knowledge_id": knowledge_id,
            "message": "Knowledge added successfully"
        }
        
    except Exception as e:
        logger.error(f"Add knowledge error: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/feedback")
async def submit_feedback(feedback: FeedbackData):
    """Submit feedback for a conversation"""
    try:
        training_interface.provide_feedback(
            conversation_id=feedback.conversation_id,
            score=feedback.score,
            notes=feedback.notes
        )
        
        return {
            "success": True,
            "message": "Feedback submitted successfully"
        }
        
    except Exception as e:
        logger.error(f"Feedback error: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/status")
async def get_status():
    """Get system status"""
    try:
        return {
            "system_status": "running",
            "uptime": "system_uptime_placeholder",
            "ai_model": ai_model.get_model_info(),
            "knowledge_base": knowledge_base.get_stats(),
            "training": training_interface.get_training_progress(),
            "realtime_updater": realtime_updater.get_status(),
            "timestamp": datetime.now().isoformat()
        }
        
    except Exception as e:
        logger.error(f"Status endpoint error: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/update")
async def manual_update(background_tasks: BackgroundTasks, update_type: str = "all"):
    """Manually trigger updates"""
    try:
        background_tasks.add_task(realtime_updater.manual_update, update_type)
        
        return {
            "success": True,
            "message": f"Manual update triggered: {update_type}",
            "timestamp": datetime.now().isoformat()
        }
        
    except Exception as e:
        logger.error(f"Manual update error: {e}")
        raise HTTPException(status_code=500, detail=str(e))

# Helper functions
async def process_chat_message(message: str) -> str:
    """Process a chat message"""
    try:
        # Search knowledge base for context
        kb_results = knowledge_base.search_knowledge(message, limit=3)
        
        # Prepare context for AI
        context = [
            {"question": item.get("title", ""), "answer": item.get("content", "")}
            for item in kb_results
        ]
        
        # Get AI response
        response = ai_model.generate_response(message, context)
        
        # Record conversation
        training_interface.record_conversation(
            user_input=message,
            assistant_response=response,
            context={"knowledge_items": len(kb_results)}
        )
        
        return response
        
    except Exception as e:
        logger.error(f"Process chat message error: {e}")
        return f"Sorry, I encountered an error: {str(e)}"

async def process_web_search(query: str) -> str:
    """Process a web search request"""
    try:
        # Search web
        search_results = web_scraper.search_web(query, num_results=3)
        
        if not search_results:
            return f"No web results found for: {query}"
        
        # Scrape top results
        scraped_content = []
        for result in search_results[:2]:  # Limit to top 2 results
            content = web_scraper.scrape_news_article(result["url"])
            if content["success"]:
                scraped_content.append({
                    "title": content.get("title", result["title"]),
                    "content": content["content"][:500],  # Limit content
                    "url": result["url"]
                })
        
        # Generate response based on search results
        if scraped_content:
            context_text = "\n\n".join([f"Title: {item['title']}\nContent: {item['content']}" 
                                       for item in scraped_content])
            
            response = ai_model.generate_response(
                f"Based on the following web search results about '{query}', provide a comprehensive answer:\n\n{context_text}",
                []
            )
            
            # Add sources
            sources = "\n\nSources:\n" + "\n".join([f"- {item['title']}: {item['url']}" 
                                                   for item in scraped_content])
            response += sources
            
            return response
        else:
            return f"Found search results for '{query}' but couldn't extract content from the pages."
            
    except Exception as e:
        logger.error(f"Process web search error: {e}")
        return f"Web search error: {str(e)}"

async def process_news_request() -> str:
    """Process a news request"""
    try:
        latest_news = rss_reader.get_latest_news(limit_per_feed=3)
        
        if not latest_news:
            return "No recent news available."
        
        news_summary = "📰 Latest News:\n\n"
        for i, news_item in enumerate(latest_news[:5]):
            title = news_item.get("title", "No title")
            description = news_item.get("description", "")[:100]
            feed_title = news_item.get("feed_title", "")
            
            news_summary += f"{i+1}. **{title}**\n"
            if description:
                news_summary += f"   {description}...\n"
            if feed_title:
                news_summary += f"   Source: {feed_title}\n"
            news_summary += "\n"
        
        return news_summary
        
    except Exception as e:
        logger.error(f"Process news request error: {e}")
        return f"News request error: {str(e)}"

# Run the application
if __name__ == "__main__":
    uvicorn.run(
        "main:app",
        host=settings.API_HOST,
        port=settings.API_PORT,
        reload=True,
        log_level="info"
    )
