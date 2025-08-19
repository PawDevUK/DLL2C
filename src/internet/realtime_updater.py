import schedule
import threading
import time
from datetime import datetime, timedelta
from typing import List, Dict, Any, Callable
import logging
import json

from config.settings import settings
from src.internet.web_scraper import web_scraper, rss_reader, api_client
from src.core.knowledge_base import knowledge_base

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class RealTimeUpdater:
    """Manages real-time information updates and background tasks"""
    
    def __init__(self):
        self.is_running = False
        self.update_thread = None
        self.update_callbacks = {}
        self.last_updates = {}
        
    def start(self):
        """Start the real-time updater"""
        if self.is_running:
            logger.warning("Real-time updater is already running")
            return
        
        self.is_running = True
        
        # Schedule periodic updates
        self._schedule_updates()
        
        # Start the scheduler thread
        self.update_thread = threading.Thread(target=self._run_scheduler, daemon=True)
        self.update_thread.start()
        
        logger.info("Real-time updater started")
    
    def stop(self):
        """Stop the real-time updater"""
        self.is_running = False
        schedule.clear()
        if self.update_thread:
            self.update_thread.join(timeout=5)
        logger.info("Real-time updater stopped")
    
    def _schedule_updates(self):
        """Schedule all periodic updates"""
        # News updates every hour
        schedule.every().hour.do(self._update_news)
        
        # Knowledge base maintenance every 6 hours
        schedule.every(6).hours.do(self._maintain_knowledge_base)
        
        # System health check every 30 minutes
        schedule.every(30).minutes.do(self._health_check)
        
        # Custom interval updates
        if settings.UPDATE_INTERVAL_MINUTES > 0:
            schedule.every(settings.UPDATE_INTERVAL_MINUTES).minutes.do(self._custom_updates)
    
    def _run_scheduler(self):
        """Run the scheduler in a separate thread"""
        logger.info("Scheduler thread started")
        while self.is_running:
            try:
                schedule.run_pending()
                time.sleep(60)  # Check every minute
            except Exception as e:
                logger.error(f"Scheduler error: {e}")
                time.sleep(60)
        logger.info("Scheduler thread stopped")
    
    def _update_news(self):
        """Update news from RSS feeds and APIs"""
        try:
            logger.info("Starting news update...")
            
            # Get latest news from RSS feeds
            latest_news = rss_reader.get_latest_news(limit_per_feed=3)
            
            # Process news entries
            new_items = 0
            for news_item in latest_news:
                # Check if we've already processed this item
                item_id = news_item.get("link", "")
                if not item_id or item_id in self.last_updates.get("news", set()):
                    continue
                
                # Add to knowledge base
                title = news_item.get("title", "")
                content = news_item.get("description", "") or news_item.get("summary", "")
                
                if title and content:
                    knowledge_base.add_knowledge(
                        title=f"News: {title}",
                        content=content,
                        category="news",
                        source_url=item_id,
                        importance_score=2,
                        metadata={
                            "type": "news",
                            "published": news_item.get("published", ""),
                            "feed_title": news_item.get("feed_title", ""),
                            "author": news_item.get("author", ""),
                            "tags": news_item.get("tags", [])
                        }
                    )
                    new_items += 1
            
            # Update last processed items
            if "news" not in self.last_updates:
                self.last_updates["news"] = set()
            
            for item in latest_news:
                link = item.get("link")
                if link:
                    self.last_updates["news"].add(link)
            
            # Keep only recent items to prevent memory growth
            if len(self.last_updates["news"]) > 1000:
                self.last_updates["news"] = set(list(self.last_updates["news"])[-500:])
            
            logger.info(f"News update completed: {new_items} new items added")
            
            # Trigger callbacks
            self._trigger_callbacks("news_update", {
                "new_items": new_items,
                "total_items": len(latest_news),
                "timestamp": datetime.now().isoformat()
            })
            
        except Exception as e:
            logger.error(f"News update failed: {e}")
    
    def _maintain_knowledge_base(self):
        """Perform knowledge base maintenance"""
        try:
            logger.info("Starting knowledge base maintenance...")
            
            stats = knowledge_base.get_stats()
            
            # Log current stats
            logger.info(f"Knowledge base stats: {stats}")
            
            # TODO: Implement cleanup of old/irrelevant items
            # TODO: Implement knowledge consolidation
            # TODO: Implement importance score recalculation
            
            logger.info("Knowledge base maintenance completed")
            
            # Trigger callbacks
            self._trigger_callbacks("kb_maintenance", {
                "stats": stats,
                "timestamp": datetime.now().isoformat()
            })
            
        except Exception as e:
            logger.error(f"Knowledge base maintenance failed: {e}")
    
    def _health_check(self):
        """Perform system health check"""
        try:
            health_status = {
                "timestamp": datetime.now().isoformat(),
                "components": {}
            }
            
            # Check knowledge base
            try:
                kb_stats = knowledge_base.get_stats()
                health_status["components"]["knowledge_base"] = {
                    "status": "healthy",
                    "total_items": kb_stats["total_items"],
                    "vector_db_available": kb_stats["vector_db_available"]
                }
            except Exception as e:
                health_status["components"]["knowledge_base"] = {
                    "status": "unhealthy",
                    "error": str(e)
                }
            
            # Check web scraper
            try:
                # Try a simple request to check internet connectivity
                test_result = web_scraper.scrape_url("https://httpbin.org/get", extract_text_only=False)
                health_status["components"]["web_scraper"] = {
                    "status": "healthy" if test_result["success"] else "degraded",
                    "internet_access": test_result["success"]
                }
            except Exception as e:
                health_status["components"]["web_scraper"] = {
                    "status": "unhealthy",
                    "error": str(e)
                }
            
            # Check RSS reader
            try:
                # Try fetching one RSS feed
                if settings.NEWS_SOURCES:
                    test_feed = rss_reader.fetch_feed(settings.NEWS_SOURCES[0])
                    health_status["components"]["rss_reader"] = {
                        "status": "healthy" if test_feed["success"] else "degraded",
                        "last_feed_check": test_feed["success"]
                    }
                else:
                    health_status["components"]["rss_reader"] = {
                        "status": "not_configured",
                        "message": "No RSS feeds configured"
                    }
            except Exception as e:
                health_status["components"]["rss_reader"] = {
                    "status": "unhealthy",
                    "error": str(e)
                }
            
            # Overall system status
            component_statuses = [comp["status"] for comp in health_status["components"].values()]
            if all(status == "healthy" for status in component_statuses):
                health_status["overall_status"] = "healthy"
            elif any(status == "unhealthy" for status in component_statuses):
                health_status["overall_status"] = "unhealthy"
            else:
                health_status["overall_status"] = "degraded"
            
            logger.info(f"Health check completed: {health_status['overall_status']}")
            
            # Trigger callbacks
            self._trigger_callbacks("health_check", health_status)
            
        except Exception as e:
            logger.error(f"Health check failed: {e}")
    
    def _custom_updates(self):
        """Run custom updates based on configuration"""
        try:
            logger.info("Running custom updates...")
            
            # Example: Update specific topics
            custom_searches = [
                "artificial intelligence news",
                "technology updates",
                "programming languages trends"
            ]
            
            for search_query in custom_searches:
                # Search for recent information
                search_results = web_scraper.search_web(search_query, num_results=3)
                
                for result in search_results:
                    # Scrape the content
                    article_data = web_scraper.scrape_news_article(result["url"])
                    
                    if article_data["success"] and article_data.get("content"):
                        # Add to knowledge base
                        knowledge_base.add_knowledge(
                            title=article_data.get("title", result["title"]),
                            content=article_data["content"][:2000],  # Limit content length
                            category="web_search",
                            source_url=result["url"],
                            importance_score=1,
                            metadata={
                                "type": "web_search",
                                "search_query": search_query,
                                "scraped_at": article_data["scraped_at"]
                            }
                        )
                
                time.sleep(2)  # Rate limiting
            
            logger.info("Custom updates completed")
            
        except Exception as e:
            logger.error(f"Custom updates failed: {e}")
    
    def add_callback(self, event_type: str, callback: Callable):
        """Add a callback for specific events"""
        if event_type not in self.update_callbacks:
            self.update_callbacks[event_type] = []
        self.update_callbacks[event_type].append(callback)
        logger.info(f"Added callback for {event_type}")
    
    def remove_callback(self, event_type: str, callback: Callable):
        """Remove a callback"""
        if event_type in self.update_callbacks:
            try:
                self.update_callbacks[event_type].remove(callback)
                logger.info(f"Removed callback for {event_type}")
            except ValueError:
                logger.warning(f"Callback not found for {event_type}")
    
    def _trigger_callbacks(self, event_type: str, data: Any):
        """Trigger callbacks for an event"""
        if event_type in self.update_callbacks:
            for callback in self.update_callbacks[event_type]:
                try:
                    callback(data)
                except Exception as e:
                    logger.error(f"Callback error for {event_type}: {e}")
    
    def manual_update(self, update_type: str = "all"):
        """Manually trigger updates"""
        logger.info(f"Manual update triggered: {update_type}")
        
        if update_type in ["all", "news"]:
            self._update_news()
        
        if update_type in ["all", "maintenance"]:
            self._maintain_knowledge_base()
        
        if update_type in ["all", "health"]:
            self._health_check()
        
        if update_type in ["all", "custom"]:
            self._custom_updates()
    
    def get_status(self) -> Dict[str, Any]:
        """Get current updater status"""
        return {
            "is_running": self.is_running,
            "scheduled_jobs": len(schedule.jobs),
            "last_updates": {
                key: len(value) if isinstance(value, set) else value
                for key, value in self.last_updates.items()
            },
            "callbacks_registered": {
                event: len(callbacks) for event, callbacks in self.update_callbacks.items()
            }
        }
    
    def add_custom_source(self, source_config: Dict[str, Any]):
        """Add a custom information source"""
        # TODO: Implement custom source addition
        # This could include new RSS feeds, websites to monitor, etc.
        logger.info(f"Custom source configuration: {source_config}")
    
    def search_and_update(self, query: str, max_results: int = 5):
        """Search for information and update knowledge base"""
        try:
            logger.info(f"Searching and updating for: {query}")
            
            # Search the web
            search_results = web_scraper.search_web(query, num_results=max_results)
            
            added_items = 0
            for result in search_results:
                # Scrape the content
                article_data = web_scraper.scrape_news_article(result["url"])
                
                if article_data["success"] and article_data.get("content"):
                    # Add to knowledge base
                    knowledge_id = knowledge_base.add_knowledge(
                        title=article_data.get("title", result["title"]),
                        content=article_data["content"][:2000],
                        category="search_update",
                        source_url=result["url"],
                        importance_score=2,
                        metadata={
                            "type": "manual_search",
                            "search_query": query,
                            "scraped_at": article_data["scraped_at"]
                        }
                    )
                    
                    if knowledge_id:
                        added_items += 1
                
                time.sleep(1)  # Rate limiting
            
            logger.info(f"Search and update completed: {added_items} items added for '{query}'")
            return {
                "success": True,
                "query": query,
                "items_added": added_items,
                "total_results": len(search_results)
            }
            
        except Exception as e:
            logger.error(f"Search and update failed for '{query}': {e}")
            return {
                "success": False,
                "query": query,
                "error": str(e)
            }

# Global updater instance
realtime_updater = RealTimeUpdater()
