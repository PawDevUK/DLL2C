import requests
from bs4 import BeautifulSoup
import feedparser
from typing import List, Dict, Optional, Any
import logging
from datetime import datetime, timedelta
import time
import hashlib
from urllib.parse import urljoin, urlparse
import json

# Conditional imports
try:
    from selenium import webdriver
    from selenium.webdriver.chrome.options import Options
    from selenium.webdriver.common.by import By
    from selenium.webdriver.support.ui import WebDriverWait
    from selenium.webdriver.support import expected_conditions as EC
    SELENIUM_AVAILABLE = True
except ImportError:
    SELENIUM_AVAILABLE = False
    webdriver = None

try:
    from newspaper import Article
    NEWSPAPER_AVAILABLE = True
except ImportError:
    NEWSPAPER_AVAILABLE = False
    Article = None

from config.settings import settings

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class WebScraper:
    """Web scraping functionality for real-time information retrieval"""
    
    def __init__(self):
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': settings.USER_AGENT,
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8',
            'Accept-Language': 'en-US,en;q=0.5',
            'Accept-Encoding': 'gzip, deflate',
            'Connection': 'keep-alive',
        })
        self.driver = None
        self.scraped_cache = {}
    
    def scrape_url(self, url: str, use_selenium: bool = False, 
                   extract_text_only: bool = True) -> Dict[str, Any]:
        """Scrape content from a URL"""
        try:
            # Check cache first
            url_hash = hashlib.md5(url.encode()).hexdigest()
            if url_hash in self.scraped_cache:
                cached_time, cached_data = self.scraped_cache[url_hash]
                if datetime.now() - cached_time < timedelta(hours=1):
                    logger.info(f"Using cached data for {url}")
                    return cached_data
            
            if use_selenium and SELENIUM_AVAILABLE:
                content = self._scrape_with_selenium(url)
            else:
                content = self._scrape_with_requests(url)
            
            if extract_text_only:
                content = self._extract_text_content(content)
            
            result = {
                "url": url,
                "content": content,
                "scraped_at": datetime.now().isoformat(),
                "success": True,
                "error": None
            }
            
            # Cache the result
            self.scraped_cache[url_hash] = (datetime.now(), result)
            
            logger.info(f"Successfully scraped {url}")
            return result
            
        except Exception as e:
            logger.error(f"Failed to scrape {url}: {e}")
            return {
                "url": url,
                "content": "",
                "scraped_at": datetime.now().isoformat(),
                "success": False,
                "error": str(e)
            }
    
    def _scrape_with_requests(self, url: str) -> str:
        """Scrape with requests library"""
        response = self.session.get(url, timeout=settings.REQUEST_TIMEOUT)
        response.raise_for_status()
        return response.text
    
    def _scrape_with_selenium(self, url: str) -> str:
        """Scrape with Selenium for JavaScript-heavy sites"""
        if not self.driver:
            self._init_selenium_driver()
        
        self.driver.get(url)
        WebDriverWait(self.driver, 10).until(
            EC.presence_of_element_located((By.TAG_NAME, "body"))
        )
        time.sleep(2)  # Allow time for dynamic content to load
        return self.driver.page_source
    
    def _init_selenium_driver(self):
        """Initialize Selenium WebDriver"""
        chrome_options = Options()
        chrome_options.add_argument("--headless")
        chrome_options.add_argument("--no-sandbox")
        chrome_options.add_argument("--disable-dev-shm-usage")
        chrome_options.add_argument(f"--user-agent={settings.USER_AGENT}")
        
        try:
            self.driver = webdriver.Chrome(options=chrome_options)
            logger.info("Selenium WebDriver initialized")
        except Exception as e:
            logger.error(f"Failed to initialize Selenium: {e}")
            raise
    
    def _extract_text_content(self, html_content: str) -> str:
        """Extract clean text from HTML"""
        soup = BeautifulSoup(html_content, 'html.parser')
        
        # Remove script and style elements
        for script in soup(["script", "style", "nav", "header", "footer"]):
            script.decompose()
        
        # Get text and clean it up
        text = soup.get_text()
        lines = (line.strip() for line in text.splitlines())
        chunks = (phrase.strip() for line in lines for phrase in line.split("  "))
        text = ' '.join(chunk for chunk in chunks if chunk)
        
        return text
    
    def scrape_news_article(self, url: str) -> Dict[str, Any]:
        """Scrape a news article with enhanced extraction"""
        if NEWSPAPER_AVAILABLE:
            try:
                article = Article(url)
                article.download()
                article.parse()
                
                return {
                    "url": url,
                    "title": article.title,
                    "content": article.text,
                    "authors": article.authors,
                    "publish_date": article.publish_date.isoformat() if article.publish_date else None,
                    "top_image": article.top_image,
                    "summary": article.summary if hasattr(article, 'summary') else "",
                    "scraped_at": datetime.now().isoformat(),
                    "success": True,
                    "error": None
                }
            except Exception as e:
                logger.error(f"Newspaper3k failed for {url}: {e}")
        
        # Fallback to regular scraping
        result = self.scrape_url(url)
        if result["success"]:
            soup = BeautifulSoup(result["content"], 'html.parser')
            
            # Try to extract title
            title_tag = soup.find('title') or soup.find('h1')
            title = title_tag.get_text().strip() if title_tag else ""
            
            # Try to extract main content
            content_selectors = [
                'article', '[role="main"]', '.content', '.article-body',
                '.post-content', '.entry-content', 'main'
            ]
            
            content = ""
            for selector in content_selectors:
                element = soup.select_one(selector)
                if element:
                    content = element.get_text().strip()
                    break
            
            if not content:
                content = result["content"]
            
            result.update({
                "title": title,
                "content": content
            })
        
        return result
    
    def search_web(self, query: str, num_results: int = 5) -> List[Dict[str, Any]]:
        """Search the web for information"""
        results = []
        
        # Use DuckDuckGo search (no API key required)
        try:
            search_url = f"https://duckduckgo.com/html/?q={query}"
            response = self.session.get(search_url, timeout=settings.REQUEST_TIMEOUT)
            soup = BeautifulSoup(response.text, 'html.parser')
            
            # Extract search results
            result_elements = soup.select('.result')[:num_results]
            
            for elem in result_elements:
                title_elem = elem.select_one('.result__title')
                link_elem = elem.select_one('.result__url')
                snippet_elem = elem.select_one('.result__snippet')
                
                if title_elem and link_elem:
                    results.append({
                        "title": title_elem.get_text().strip(),
                        "url": link_elem.get_text().strip(),
                        "snippet": snippet_elem.get_text().strip() if snippet_elem else "",
                        "search_query": query
                    })
            
            logger.info(f"Found {len(results)} search results for: {query}")
            
        except Exception as e:
            logger.error(f"Web search failed: {e}")
        
        return results
    
    def scrape_multiple_urls(self, urls: List[str], delay: float = 1.0) -> List[Dict[str, Any]]:
        """Scrape multiple URLs with rate limiting"""
        results = []
        
        for i, url in enumerate(urls[:settings.MAX_SCRAPING_PAGES]):
            if i > 0:
                time.sleep(delay)  # Rate limiting
            
            result = self.scrape_url(url)
            results.append(result)
            
            logger.info(f"Scraped {i+1}/{len(urls[:settings.MAX_SCRAPING_PAGES])}: {url}")
        
        return results
    
    def extract_links(self, url: str, base_url: str = None) -> List[str]:
        """Extract all links from a webpage"""
        try:
            content = self._scrape_with_requests(url)
            soup = BeautifulSoup(content, 'html.parser')
            
            links = []
            for link in soup.find_all('a', href=True):
                href = link['href']
                if base_url:
                    href = urljoin(base_url, href)
                elif href.startswith('/'):
                    parsed_url = urlparse(url)
                    href = f"{parsed_url.scheme}://{parsed_url.netloc}{href}"
                
                if href.startswith(('http://', 'https://')):
                    links.append(href)
            
            return list(set(links))  # Remove duplicates
            
        except Exception as e:
            logger.error(f"Failed to extract links from {url}: {e}")
            return []
    
    def close(self):
        """Clean up resources"""
        if self.driver:
            self.driver.quit()
        self.session.close()

class RSSFeedReader:
    """RSS feed reader for news and updates"""
    
    def __init__(self):
        self.feeds_cache = {}
    
    def fetch_feed(self, feed_url: str) -> Dict[str, Any]:
        """Fetch and parse an RSS feed"""
        try:
            # Check cache
            if feed_url in self.feeds_cache:
                cached_time, cached_data = self.feeds_cache[feed_url]
                if datetime.now() - cached_time < timedelta(minutes=30):
                    return cached_data
            
            feed = feedparser.parse(feed_url)
            
            if feed.bozo:
                logger.warning(f"Feed parsing issues for {feed_url}: {feed.bozo_exception}")
            
            entries = []
            for entry in feed.entries:
                entries.append({
                    "title": getattr(entry, 'title', ''),
                    "link": getattr(entry, 'link', ''),
                    "description": getattr(entry, 'description', ''),
                    "published": getattr(entry, 'published', ''),
                    "published_parsed": getattr(entry, 'published_parsed', None),
                    "summary": getattr(entry, 'summary', ''),
                    "author": getattr(entry, 'author', ''),
                    "tags": [tag.term for tag in getattr(entry, 'tags', [])]
                })
            
            result = {
                "feed_url": feed_url,
                "title": getattr(feed.feed, 'title', ''),
                "description": getattr(feed.feed, 'description', ''),
                "link": getattr(feed.feed, 'link', ''),
                "updated": getattr(feed.feed, 'updated', ''),
                "entries": entries,
                "fetched_at": datetime.now().isoformat(),
                "success": True,
                "error": None
            }
            
            # Cache the result
            self.feeds_cache[feed_url] = (datetime.now(), result)
            
            logger.info(f"Fetched {len(entries)} entries from {feed_url}")
            return result
            
        except Exception as e:
            logger.error(f"Failed to fetch feed {feed_url}: {e}")
            return {
                "feed_url": feed_url,
                "entries": [],
                "fetched_at": datetime.now().isoformat(),
                "success": False,
                "error": str(e)
            }
    
    def fetch_multiple_feeds(self, feed_urls: List[str]) -> List[Dict[str, Any]]:
        """Fetch multiple RSS feeds"""
        results = []
        for feed_url in feed_urls:
            result = self.fetch_feed(feed_url)
            results.append(result)
            time.sleep(0.5)  # Rate limiting
        return results
    
    def get_latest_news(self, limit_per_feed: int = 5) -> List[Dict[str, Any]]:
        """Get latest news from configured feeds"""
        all_entries = []
        
        for feed_url in settings.NEWS_SOURCES:
            feed_data = self.fetch_feed(feed_url)
            if feed_data["success"]:
                for entry in feed_data["entries"][:limit_per_feed]:
                    entry["feed_title"] = feed_data["title"]
                    entry["feed_url"] = feed_url
                    all_entries.append(entry)
        
        # Sort by published date (newest first)
        def get_pub_time(entry):
            pub_parsed = entry.get("published_parsed")
            if pub_parsed:
                return datetime(*pub_parsed[:6])
            return datetime.min
        
        all_entries.sort(key=get_pub_time, reverse=True)
        
        logger.info(f"Retrieved {len(all_entries)} latest news entries")
        return all_entries

class APIClient:
    """Client for various APIs"""
    
    def __init__(self):
        self.session = requests.Session()
        self.session.headers.update({'User-Agent': settings.USER_AGENT})
    
    def get_weather(self, location: str) -> Dict[str, Any]:
        """Get weather information (using free weather API)"""
        try:
            # Using wttr.in free weather service
            url = f"https://wttr.in/{location}?format=j1"
            response = self.session.get(url, timeout=settings.REQUEST_TIMEOUT)
            response.raise_for_status()
            
            data = response.json()
            current = data.get("current_condition", [{}])[0]
            
            return {
                "location": location,
                "temperature": current.get("temp_C", ""),
                "condition": current.get("weatherDesc", [{}])[0].get("value", ""),
                "humidity": current.get("humidity", ""),
                "wind_speed": current.get("windspeedKmph", ""),
                "feels_like": current.get("FeelsLikeC", ""),
                "success": True,
                "error": None
            }
            
        except Exception as e:
            logger.error(f"Weather API failed: {e}")
            return {
                "location": location,
                "success": False,
                "error": str(e)
            }
    
    def get_news_api(self, query: str = "", category: str = "") -> Dict[str, Any]:
        """Get news from News API (if API key is available)"""
        if not settings.NEWS_API_KEY:
            return {"success": False, "error": "News API key not configured"}
        
        try:
            url = "https://newsapi.org/v2/top-headlines"
            params = {
                "apiKey": settings.NEWS_API_KEY,
                "country": "us",
                "pageSize": 10
            }
            
            if query:
                params["q"] = query
            if category:
                params["category"] = category
            
            response = self.session.get(url, params=params, timeout=settings.REQUEST_TIMEOUT)
            response.raise_for_status()
            
            return {
                "success": True,
                "data": response.json(),
                "error": None
            }
            
        except Exception as e:
            logger.error(f"News API failed: {e}")
            return {
                "success": False,
                "error": str(e)
            }

# Global instances
web_scraper = WebScraper()
rss_reader = RSSFeedReader()
api_client = APIClient()
