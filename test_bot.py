#!/usr/bin/env python3
"""
Simple test script for the Campfire RSS Feed Bot.
This script tests basic functionality without posting to Campfire.
"""

import asyncio
import logging
from config import Config
from database import ArticleDatabase
from rss_monitor import RSSMonitor

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

async def test_rss_feeds():
    """Test RSS feed fetching without posting to Campfire."""
    print("🧪 Testing Campfire RSS Feed Bot...")
    
    # Initialize components
    config = Config()
    database = ArticleDatabase()
    rss_monitor = RSSMonitor(config, database)
    
    print(f"📰 Testing {len(config.feeds)} RSS feeds...")
    
    # Test each feed individually
    for name, url in config.feeds.items():
        try:
            print(f"  Testing {name}...")
            articles = await rss_monitor.check_feed(name, url)
            print(f"    ✅ Found {len(articles)} new articles")
            
            # Show first article as example
            if articles:
                article = articles[0]
                print(f"    📄 Example: {article['title'][:60]}...")
                
        except Exception as e:
            print(f"    ❌ Error: {e}")
    
    # Test database functionality
    print("\n🗄️ Testing database...")
    stats = database.get_stats()
    print(f"  Total articles in database: {stats.get('total_articles', 0)}")
    print(f"  Articles today: {stats.get('today_articles', 0)}")
    
    print("\n✅ Test completed!")

if __name__ == "__main__":
    asyncio.run(test_rss_feeds())
