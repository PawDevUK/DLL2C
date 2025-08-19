import json
import sqlite3
from datetime import datetime
from typing import List, Dict, Optional, Any
from pathlib import Path
import logging

from config.settings import settings

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class TrainingDataManager:
    """Manages training data collection from AI assistants"""
    
    def __init__(self):
        self.db_path = settings.TRAINING_DIR / "training_data.db"
        self.init_database()
    
    def init_database(self):
        """Initialize the training database"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            
            # Training conversations table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS conversations (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    session_id TEXT NOT NULL,
                    timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
                    user_input TEXT NOT NULL,
                    assistant_response TEXT NOT NULL,
                    context TEXT,
                    feedback_score INTEGER,
                    feedback_notes TEXT,
                    source_assistant TEXT,
                    topic_category TEXT
                )
            """)
            
            # Training examples table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS training_examples (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
                    input_text TEXT NOT NULL,
                    expected_output TEXT NOT NULL,
                    example_type TEXT NOT NULL,
                    difficulty_level INTEGER DEFAULT 1,
                    tags TEXT,
                    created_by TEXT
                )
            """)
            
            # Knowledge snippets table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS knowledge_snippets (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
                    title TEXT NOT NULL,
                    content TEXT NOT NULL,
                    source_url TEXT,
                    category TEXT,
                    importance_score INTEGER DEFAULT 1,
                    created_by TEXT
                )
            """)
            
            conn.commit()
    
    def add_conversation(self, session_id: str, user_input: str, assistant_response: str,
                        context: Dict = None, source_assistant: str = "unknown") -> int:
        """Add a conversation to the training data"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute("""
                INSERT INTO conversations 
                (session_id, user_input, assistant_response, context, source_assistant)
                VALUES (?, ?, ?, ?, ?)
            """, (session_id, user_input, assistant_response, 
                  json.dumps(context) if context else None, source_assistant))
            
            conversation_id = cursor.lastrowid
            conn.commit()
            logger.info(f"Added conversation {conversation_id} to training data")
            return conversation_id
    
    def add_training_example(self, input_text: str, expected_output: str, 
                           example_type: str, difficulty_level: int = 1,
                           tags: List[str] = None, created_by: str = "assistant") -> int:
        """Add a training example"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute("""
                INSERT INTO training_examples 
                (input_text, expected_output, example_type, difficulty_level, tags, created_by)
                VALUES (?, ?, ?, ?, ?, ?)
            """, (input_text, expected_output, example_type, difficulty_level,
                  json.dumps(tags) if tags else None, created_by))
            
            example_id = cursor.lastrowid
            conn.commit()
            logger.info(f"Added training example {example_id}")
            return example_id
    
    def add_knowledge_snippet(self, title: str, content: str, source_url: str = None,
                            category: str = None, importance_score: int = 1,
                            created_by: str = "assistant") -> int:
        """Add a knowledge snippet"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute("""
                INSERT INTO knowledge_snippets 
                (title, content, source_url, category, importance_score, created_by)
                VALUES (?, ?, ?, ?, ?, ?)
            """, (title, content, source_url, category, importance_score, created_by))
            
            snippet_id = cursor.lastrowid
            conn.commit()
            logger.info(f"Added knowledge snippet {snippet_id}: {title}")
            return snippet_id
    
    def get_conversations(self, limit: int = 100, session_id: str = None) -> List[Dict]:
        """Retrieve conversations for training"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            
            if session_id:
                cursor.execute("""
                    SELECT * FROM conversations 
                    WHERE session_id = ? 
                    ORDER BY timestamp DESC 
                    LIMIT ?
                """, (session_id, limit))
            else:
                cursor.execute("""
                    SELECT * FROM conversations 
                    ORDER BY timestamp DESC 
                    LIMIT ?
                """, (limit,))
            
            columns = [desc[0] for desc in cursor.description]
            return [dict(zip(columns, row)) for row in cursor.fetchall()]
    
    def get_training_examples(self, example_type: str = None, limit: int = 100) -> List[Dict]:
        """Retrieve training examples"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            
            if example_type:
                cursor.execute("""
                    SELECT * FROM training_examples 
                    WHERE example_type = ? 
                    ORDER BY timestamp DESC 
                    LIMIT ?
                """, (example_type, limit))
            else:
                cursor.execute("""
                    SELECT * FROM training_examples 
                    ORDER BY timestamp DESC 
                    LIMIT ?
                """, (limit,))
            
            columns = [desc[0] for desc in cursor.description]
            return [dict(zip(columns, row)) for row in cursor.fetchall()]
    
    def update_conversation_feedback(self, conversation_id: int, feedback_score: int,
                                   feedback_notes: str = None):
        """Update feedback for a conversation"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute("""
                UPDATE conversations 
                SET feedback_score = ?, feedback_notes = ?
                WHERE id = ?
            """, (feedback_score, feedback_notes, conversation_id))
            conn.commit()
            logger.info(f"Updated feedback for conversation {conversation_id}")
    
    def get_training_stats(self) -> Dict[str, Any]:
        """Get training data statistics"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            
            # Count conversations
            cursor.execute("SELECT COUNT(*) FROM conversations")
            total_conversations = cursor.fetchone()[0]
            
            # Count training examples
            cursor.execute("SELECT COUNT(*) FROM training_examples")
            total_examples = cursor.fetchone()[0]
            
            # Count knowledge snippets
            cursor.execute("SELECT COUNT(*) FROM knowledge_snippets")
            total_knowledge = cursor.fetchone()[0]
            
            # Get recent activity
            cursor.execute("""
                SELECT DATE(timestamp) as date, COUNT(*) as count
                FROM conversations 
                WHERE timestamp >= date('now', '-7 days')
                GROUP BY DATE(timestamp)
                ORDER BY date DESC
            """)
            recent_activity = cursor.fetchall()
            
            return {
                "total_conversations": total_conversations,
                "total_examples": total_examples,
                "total_knowledge": total_knowledge,
                "recent_activity": [{"date": row[0], "count": row[1]} for row in recent_activity]
            }
    
    def export_training_data(self, output_file: Path = None, format: str = "json") -> str:
        """Export training data to file"""
        if not output_file:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            output_file = settings.TRAINING_DIR / f"training_export_{timestamp}.{format}"
        
        data = {
            "conversations": self.get_conversations(limit=10000),
            "examples": self.get_training_examples(limit=10000),
            "knowledge": self.get_knowledge_snippets(limit=10000),
            "export_timestamp": datetime.now().isoformat(),
            "stats": self.get_training_stats()
        }
        
        if format == "json":
            with open(output_file, 'w', encoding='utf-8') as f:
                json.dump(data, f, indent=2, ensure_ascii=False, default=str)
        else:
            raise ValueError(f"Unsupported format: {format}")
        
        logger.info(f"Exported training data to {output_file}")
        return str(output_file)
    
    def get_knowledge_snippets(self, category: str = None, limit: int = 100) -> List[Dict]:
        """Retrieve knowledge snippets"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            
            if category:
                cursor.execute("""
                    SELECT * FROM knowledge_snippets 
                    WHERE category = ? 
                    ORDER BY importance_score DESC, timestamp DESC 
                    LIMIT ?
                """, (category, limit))
            else:
                cursor.execute("""
                    SELECT * FROM knowledge_snippets 
                    ORDER BY importance_score DESC, timestamp DESC 
                    LIMIT ?
                """, (limit,))
            
            columns = [desc[0] for desc in cursor.description]
            return [dict(zip(columns, row)) for row in cursor.fetchall()]

class AssistantTrainingInterface:
    """Interface for AI assistants to interact with the training system"""
    
    def __init__(self):
        self.training_manager = TrainingDataManager()
        self.current_session = None
    
    def start_training_session(self, assistant_name: str = "assistant", 
                             session_topic: str = None) -> str:
        """Start a new training session"""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        self.current_session = f"{assistant_name}_{timestamp}"
        
        logger.info(f"Started training session: {self.current_session}")
        if session_topic:
            logger.info(f"Session topic: {session_topic}")
        
        return self.current_session
    
    def provide_example(self, user_question: str, expected_answer: str,
                       example_type: str = "qa", difficulty: int = 1,
                       tags: List[str] = None) -> int:
        """Provide a training example"""
        return self.training_manager.add_training_example(
            input_text=user_question,
            expected_output=expected_answer,
            example_type=example_type,
            difficulty_level=difficulty,
            tags=tags,
            created_by=self.current_session or "assistant"
        )
    
    def provide_knowledge(self, title: str, content: str, source_url: str = None,
                         category: str = None, importance: int = 1) -> int:
        """Provide knowledge for the AI to learn"""
        return self.training_manager.add_knowledge_snippet(
            title=title,
            content=content,
            source_url=source_url,
            category=category,
            importance_score=importance,
            created_by=self.current_session or "assistant"
        )
    
    def record_conversation(self, user_input: str, assistant_response: str,
                          context: Dict = None) -> int:
        """Record a conversation for training"""
        if not self.current_session:
            self.start_training_session()
        
        return self.training_manager.add_conversation(
            session_id=self.current_session,
            user_input=user_input,
            assistant_response=assistant_response,
            context=context,
            source_assistant=self.current_session
        )
    
    def provide_feedback(self, conversation_id: int, score: int, notes: str = None):
        """Provide feedback on a conversation"""
        self.training_manager.update_conversation_feedback(
            conversation_id=conversation_id,
            feedback_score=score,
            feedback_notes=notes
        )
    
    def get_training_progress(self) -> Dict[str, Any]:
        """Get current training progress"""
        return self.training_manager.get_training_stats()
    
    def suggest_training_areas(self) -> List[str]:
        """Suggest areas that need more training data"""
        stats = self.training_manager.get_training_stats()
        suggestions = []
        
        if stats["total_conversations"] < 100:
            suggestions.append("More conversational examples needed")
        
        if stats["total_examples"] < 50:
            suggestions.append("More structured training examples needed")
        
        if stats["total_knowledge"] < 20:
            suggestions.append("More knowledge snippets needed")
        
        # Check for recent activity
        if not stats["recent_activity"]:
            suggestions.append("No recent training activity - consider adding fresh examples")
        
        return suggestions if suggestions else ["Training data looks sufficient"]

# Global training interface
training_interface = AssistantTrainingInterface()
