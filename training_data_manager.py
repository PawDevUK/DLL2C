# Training Data Manager
# This module manages loading and tracking of training data from separate topic files

import sqlite3
import hashlib
import json
from typing import List, Dict, Any, Set
import os

class TrainingDataManager:
    def __init__(self, db_path: str = "training_data.db"):
        self.db_path = db_path
        self.init_database()
    
    def init_database(self):
        """Initialize database with tables for tracking trained content"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Table to track what content has been trained
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS trained_content (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                content_hash TEXT UNIQUE,
                content_type TEXT,
                category TEXT,
                source_file TEXT,
                trained_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # Table to store training metrics
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS training_metrics (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                session_id TEXT,
                total_examples INTEGER,
                new_examples INTEGER,
                skipped_examples INTEGER,
                training_time REAL,
                timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        conn.commit()
        conn.close()
    
    def get_content_hash(self, content: Dict[str, Any]) -> str:
        """Generate a hash for content to track if it's already been trained"""
        # Create a normalized string representation for hashing
        content_str = json.dumps(content, sort_keys=True)
        return hashlib.md5(content_str.encode()).hexdigest()
    
    def is_content_trained(self, content: Dict[str, Any]) -> bool:
        """Check if content has already been trained"""
        content_hash = self.get_content_hash(content)
        
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('SELECT 1 FROM trained_content WHERE content_hash = ?', (content_hash,))
        result = cursor.fetchone()
        
        conn.close()
        return result is not None
    
    def mark_content_trained(self, content: Dict[str, Any], content_type: str, 
                           category: str, source_file: str):
        """Mark content as trained in the database"""
        content_hash = self.get_content_hash(content)
        
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        try:
            cursor.execute('''
                INSERT INTO trained_content (content_hash, content_type, category, source_file)
                VALUES (?, ?, ?, ?)
            ''', (content_hash, content_type, category, source_file))
            conn.commit()
        except sqlite3.IntegrityError:
            # Content already exists, which is fine
            pass
        
        conn.close()
    
    def get_untrained_content(self, content_list: List[Dict[str, Any]], 
                            content_type: str, source_file: str) -> List[Dict[str, Any]]:
        """Filter out content that has already been trained"""
        untrained = []
        
        for content in content_list:
            if not self.is_content_trained(content):
                untrained.append(content)
        
        return untrained
    
    def load_training_data_from_file(self, file_path: str) -> Dict[str, List[Dict[str, Any]]]:
        """Load training data from a Python file and return untrained content"""
        try:
            # Import the module dynamically
            import importlib.util
            spec = importlib.util.spec_from_file_location("training_module", file_path)
            module = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(module)
            
            result = {}
            
            # Look for training data arrays in the module
            for attr_name in dir(module):
                if attr_name.endswith('_EXAMPLES') or attr_name.endswith('_KNOWLEDGE'):
                    content_list = getattr(module, attr_name)
                    if isinstance(content_list, list):
                        content_type = 'examples' if attr_name.endswith('_EXAMPLES') else 'knowledge'
                        untrained = self.get_untrained_content(content_list, content_type, file_path)
                        result[attr_name] = untrained
            
            return result
            
        except Exception as e:
            print(f"Error loading training data from {file_path}: {e}")
            return {}
    
    def get_all_training_files(self, training_data_dir: str = "training_data") -> List[str]:
        """Get all Python training data files in the training_data directory"""
        training_files = []
        
        if os.path.exists(training_data_dir):
            for filename in os.listdir(training_data_dir):
                if filename.endswith('.py') and not filename.startswith('__'):
                    training_files.append(os.path.join(training_data_dir, filename))
        
        return training_files
    
    def load_all_untrained_content(self) -> Dict[str, Dict[str, List[Dict[str, Any]]]]:
        """Load all untrained content from all training data files"""
        all_content = {}
        training_files = self.get_all_training_files()
        
        for file_path in training_files:
            filename = os.path.basename(file_path)
            content = self.load_training_data_from_file(file_path)
            if content:
                all_content[filename] = content
        
        return all_content
    
    def record_training_session(self, session_id: str, total_examples: int, 
                              new_examples: int, training_time: float):
        """Record metrics from a training session"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            INSERT INTO training_metrics 
            (session_id, total_examples, new_examples, skipped_examples, training_time)
            VALUES (?, ?, ?, ?, ?)
        ''', (session_id, total_examples, new_examples, total_examples - new_examples, training_time))
        
        conn.commit()
        conn.close()
    
    def get_training_stats(self) -> Dict[str, Any]:
        """Get statistics about training progress"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Get total trained content count
        cursor.execute('SELECT COUNT(*) FROM trained_content')
        total_trained = cursor.fetchone()[0]
        
        # Get content by category
        cursor.execute('''
            SELECT category, COUNT(*) 
            FROM trained_content 
            GROUP BY category
        ''')
        by_category = dict(cursor.fetchall())
        
        # Get recent training sessions
        cursor.execute('''
            SELECT COUNT(*), SUM(new_examples), AVG(training_time)
            FROM training_metrics 
            WHERE timestamp > datetime('now', '-7 days')
        ''')
        recent_stats = cursor.fetchone()
        
        conn.close()
        
        return {
            'total_trained_items': total_trained,
            'by_category': by_category,
            'recent_sessions': recent_stats[0] or 0,
            'recent_new_examples': recent_stats[1] or 0,
            'avg_training_time': recent_stats[2] or 0
        }

# Example usage functions
def demonstrate_smart_loading():
    """Demonstrate how the smart loading system works"""
    manager = TrainingDataManager()
    
    print("=== Training Data Manager Demo ===")
    
    # Load all untrained content
    untrained_content = manager.load_all_untrained_content()
    
    total_new_items = 0
    for filename, file_content in untrained_content.items():
        print(f"\nFrom {filename}:")
        for array_name, items in file_content.items():
            print(f"  {array_name}: {len(items)} new items")
            total_new_items += len(items)
    
    print(f"\nTotal new items to train: {total_new_items}")
    
    # Show training stats
    stats = manager.get_training_stats()
    print(f"\nTraining Statistics:")
    print(f"  Total trained items: {stats['total_trained_items']}")
    print(f"  By category: {stats['by_category']}")
    print(f"  Recent sessions: {stats['recent_sessions']}")

if __name__ == "__main__":
    demonstrate_smart_loading()
