"""
RSS Monitor
Handles RSS feed parsing and monitoring for new articles.
"""

import aiohttp
import asyncio
import logging
from datetime import datetime, timezone
from typing import Dict, List, Optional
import feedparser
import hashlib
from database import ArticleDatabase


class RSSMonitor:
    """Monitors RSS feeds for new articles."""
    
    def __init__(self, config, database: ArticleDatabase):
        self.config = config
        self.database = database
        self.logger = logging.getLogger(__name__)
        self.last_check_times = {}  # Track last check time per feed
        
    def _generate_article_hash(self, article: Dict) -> str:
        """Generate a unique hash for an article."""
        # Use title, link, and source to create a unique identifier
        content = f"{article.get('title', '')}{article.get('link', '')}{article.get('source', '')}"
        return hashlib.md5(content.encode()).hexdigest()
        
    def _parse_article(self, entry, source: str) -> Optional[Dict]:
        """Parse a single RSS entry into our article format."""
        try:
            # Extract basic information
            title = entry.get('title', '').strip()
            link = entry.get('link', '').strip()
            
            if not title or not link:
                return None
                
            # Parse published date
            published = None
            if hasattr(entry, 'published_parsed') and entry.published_parsed:
                try:
                    published_dt = datetime(*entry.published_parsed[:6])
                    published = published_dt.strftime('%Y-%m-%d %H:%M UTC')
                except:
                    pass
                    
            # Extract description/summary
            description = ''
            if hasattr(entry, 'summary'):
                description = entry.summary.strip()
            elif hasattr(entry, 'description'):
                description = entry.description.strip()
                
            article = {
                'title': title,
                'link': link,
                'source': source,
                'published': published,
                'description': description,
                'hash': self._generate_article_hash({
                    'title': title,
                    'link': link
                })
            }
            
            return article
            
        except Exception as e:
            self.logger.warning(f"Error parsing article from {source}: {e}")
            return None
            
    async def _fetch_feed(self, name: str, url: str) -> List[Dict]:
        """Fetch and parse a single RSS feed."""
        try:
            async with aiohttp.ClientSession() as session:
                async with session.get(url, timeout=30) as response:
                    if response.status == 200:
                        content = await response.text()
                        feed = feedparser.parse(content)
                        
                        if feed.bozo:
                            self.logger.warning(f"Feed {name} has parsing issues: {feed.bozo_exception}")
                            
                        articles = []
                        for entry in feed.entries[:10]:  # Limit to 10 most recent
                            article = self._parse_article(entry, name)
                            if article and not self.database.is_article_posted(article):
                                articles.append(article)
                                
                        self.logger.info(f"Fetched {len(articles)} new articles from {name}")
                        return articles
                    else:
                        self.logger.error(f"Failed to fetch {name}: HTTP {response.status}")
                        return []
                        
        except asyncio.TimeoutError:
            self.logger.error(f"Timeout fetching feed {name}")
            return []
        except Exception as e:
            self.logger.error(f"Error fetching feed {name}: {e}")
            return []
            
    async def check_feed(self, name: str, url: str) -> List[Dict]:
        """Check a single RSS feed for new articles."""
        self.logger.debug(f"Checking feed: {name}")
        articles = await self._fetch_feed(name, url)
        
        # Update last check time
        self.last_check_times[name] = datetime.now(timezone.utc)
        
        return articles
        
    async def check_all_feeds(self) -> List[Dict]:
        """Check all configured RSS feeds for new articles."""
        all_articles = []
        
        # Create tasks for all feeds
        tasks = []
        for name, url in self.config.feeds.items():
            task = self.check_feed(name, url)
            tasks.append(task)
            
        # Run all tasks concurrently
        results = await asyncio.gather(*tasks, return_exceptions=True)
        
        # Collect results
        for result in results:
            if isinstance(result, list):
                all_articles.extend(result)
            elif isinstance(result, Exception):
                self.logger.error(f"Feed check failed: {result}")
                
        # Sort by published date (newest first), handle None values
        all_articles.sort(key=lambda x: x.get('published', '') or '', reverse=True)
        
        self.logger.info(f"Found {len(all_articles)} total new articles")
        return all_articles
        
    def get_feed_status(self) -> Dict[str, Dict]:
        """Get status information for all feeds."""
        status = {}
        current_time = datetime.now(timezone.utc)
        
        for name in self.config.feeds.keys():
            last_check = self.last_check_times.get(name)
            if last_check:
                time_since = (current_time - last_check).total_seconds()
                status[name] = {
                    'last_check': last_check.isoformat(),
                    'seconds_ago': int(time_since),
                    'status': 'healthy' if time_since < self.config.check_interval * 2 else 'stale'
                }
            else:
                status[name] = {
                    'last_check': 'never',
                    'seconds_ago': None,
                    'status': 'never_checked'
                }
                
        return status
        
    def get_stats(self) -> Dict:
        """Get overall statistics."""
        return {
            'total_feeds': len(self.config.feeds),
            'seen_articles': len(self.seen_articles),
            'last_check_times': self.last_check_times
        }
