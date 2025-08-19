import os
from pathlib import Path
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

class Settings:
    # Project paths
    PROJECT_ROOT = Path(__file__).parent.parent
    DATA_DIR = PROJECT_ROOT / "data"
    MODELS_DIR = DATA_DIR / "models"
    TRAINING_DIR = DATA_DIR / "training"
    KNOWLEDGE_DIR = DATA_DIR / "knowledge"
    
    # API settings
    API_HOST = os.getenv("API_HOST", "localhost")
    API_PORT = int(os.getenv("API_PORT", 8000))
    
    # AI Model settings
    DEFAULT_MODEL = os.getenv("DEFAULT_MODEL", "ollama:llama2")
    MODEL_TEMPERATURE = float(os.getenv("MODEL_TEMPERATURE", 0.7))
    MAX_TOKENS = int(os.getenv("MAX_TOKENS", 2048))
    
    # Knowledge base settings
    VECTOR_DB_PATH = KNOWLEDGE_DIR / "vector_db"
    EMBEDDING_MODEL = os.getenv("EMBEDDING_MODEL", "sentence-transformers/all-MiniLM-L6-v2")
    
    # Internet access settings
    USER_AGENT = "LocalAI-Assistant/1.0"
    REQUEST_TIMEOUT = int(os.getenv("REQUEST_TIMEOUT", 30))
    MAX_SCRAPING_PAGES = int(os.getenv("MAX_SCRAPING_PAGES", 10))
    
    # Real-time updates
    UPDATE_INTERVAL_MINUTES = int(os.getenv("UPDATE_INTERVAL_MINUTES", 60))
    NEWS_SOURCES = [
        "https://feeds.bbci.co.uk/news/rss.xml",
        "https://rss.cnn.com/rss/edition.rss",
        "https://feeds.reuters.com/reuters/topNews"
    ]
    
    # API Keys (optional)
    OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
    ANTHROPIC_API_KEY = os.getenv("ANTHROPIC_API_KEY")
    NEWS_API_KEY = os.getenv("NEWS_API_KEY")
    
    # Training settings
    TRAINING_DATA_LIMIT = int(os.getenv("TRAINING_DATA_LIMIT", 10000))
    AUTO_SAVE_INTERVAL = int(os.getenv("AUTO_SAVE_INTERVAL", 100))
    
    @classmethod
    def ensure_directories(cls):
        """Create necessary directories if they don't exist"""
        for dir_path in [cls.DATA_DIR, cls.MODELS_DIR, cls.TRAINING_DIR, cls.KNOWLEDGE_DIR]:
            dir_path.mkdir(parents=True, exist_ok=True)

settings = Settings()
settings.ensure_directories()
