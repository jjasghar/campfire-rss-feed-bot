#!/usr/bin/env python3
"""
Campfire RSS Feed Bot
A Python bot that monitors RSS feeds and posts new articles to Campfire rooms.
"""

import asyncio
import logging
import signal
import sys
from datetime import datetime
from typing import Dict, List, Optional

from config import Config
from campfire_client import CampfireClient
from rss_monitor import RSSMonitor
from url_shortener import URLShortener
from database import ArticleDatabase


class CampfireRSSBot:
    """Main bot class that orchestrates RSS monitoring and Campfire posting."""
    
    def __init__(self):
        self.config = Config()
        self.database = ArticleDatabase()
        self.campfire_client = CampfireClient(self.config)
        self.rss_monitor = RSSMonitor(self.config, self.database)
        self.url_shortener = URLShortener(self.config)
        self.running = False
        self.setup_logging()
        
    def setup_logging(self):
        """Set up logging configuration."""
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
            handlers=[
                logging.FileHandler('campfire_rss_bot.log'),
                logging.StreamHandler(sys.stdout)
            ]
        )
        self.logger = logging.getLogger(__name__)
        
    def format_announcement(self, article: Dict) -> str:
        """Format an article for announcement in Campfire."""
        title = article.get('title', 'Untitled')
        link = article.get('link', '')
        source = article.get('source', 'Unknown')
        published = article.get('published', '')
        
        # Check for breaking news keywords
        breaking_keywords = ['BREAKING', 'URGENT', 'ALERT', 'DEVELOPING', 'JUST IN', 'LIVE']
        is_breaking = any(keyword in title.upper() for keyword in breaking_keywords)
        breaking_emoji = "🚨 " if is_breaking else ""
        
        # For now, just use the original link (we'll add async URL shortening later)
        link_display = link if link else "No link available"
            
        # Format the announcement
        announcement = f"{breaking_emoji}**{source}**: {title}"
        if link_display and link_display != "No link available":
            announcement += f"\n🔗 {link_display}"
        if published:
            announcement += f"\n📅 {published}"
            
        return announcement
        
    async def check_feeds(self):
        """Check all RSS feeds for new articles."""
        try:
            new_articles = await self.rss_monitor.check_all_feeds()
            
            for article in new_articles:
                # Try to shorten URL if Bit.ly is configured
                link = article.get('link', '')
                if link and self.config.bitly_access_token:
                    try:
                        short_url = await self.url_shortener.shorten_url(link)
                        if short_url:
                            article['link'] = short_url
                    except Exception as e:
                        self.logger.warning(f"Failed to shorten URL: {e}")
                
                # Mark article as posted in database before sending
                self.database.mark_article_posted(article)
                
                announcement = self.format_announcement(article)
                await self.campfire_client.send_message(announcement)
                self.logger.info(f"Posted new article: {article.get('title', 'Untitled')}")
                
        except Exception as e:
            self.logger.error(f"Error checking feeds: {e}")
            
    async def run(self):
        """Main bot loop."""
        self.logger.info("Starting Campfire RSS Feed Bot...")
        
        # Test Campfire connection
        if not await self.campfire_client.test_connection():
            self.logger.error("Failed to connect to Campfire. Exiting.")
            return
            
        # Send startup message
        startup_msg = self.config.get_startup_message()
        await self.campfire_client.send_message(startup_msg)
        
        self.running = True
        self.logger.info(f"Bot started. Monitoring {len(self.config.feeds)} feeds every {self.config.check_interval} seconds.")
        
        # Clean up old articles on startup
        cleaned = self.database.cleanup_old_articles(30)  # Remove articles older than 30 days
        if cleaned > 0:
            self.logger.info(f"Cleaned up {cleaned} old articles from database")
        
        try:
            while self.running:
                await self.check_feeds()
                await asyncio.sleep(self.config.check_interval)
                
        except KeyboardInterrupt:
            self.logger.info("Received interrupt signal. Shutting down...")
        except Exception as e:
            self.logger.error(f"Unexpected error: {e}")
        finally:
            await self.shutdown()
            
    async def shutdown(self):
        """Graceful shutdown."""
        self.running = False
        goodbye_msg = self.config.get_goodbye_message()
        await self.campfire_client.send_message(goodbye_msg)
        self.logger.info("Bot shutdown complete.")


def signal_handler(signum, frame):
    """Handle shutdown signals."""
    print(f"\nReceived signal {signum}. Shutting down...")
    sys.exit(0)


async def main():
    """Main entry point."""
    # Set up signal handlers
    signal.signal(signal.SIGINT, signal_handler)
    signal.signal(signal.SIGTERM, signal_handler)
    
    bot = CampfireRSSBot()
    await bot.run()


if __name__ == "__main__":
    asyncio.run(main())
