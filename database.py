"""
Database module for tracking posted articles.
"""

import sqlite3
import logging
from datetime import datetime, timezone
from typing import List, Dict, Optional
import hashlib


class ArticleDatabase:
    """SQLite database for tracking posted articles."""
    
    def __init__(self, db_path: str = "articles.db"):
        self.db_path = db_path
        self.logger = logging.getLogger(__name__)
        self._init_database()
        
    def _init_database(self):
        """Initialize the database with required tables."""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                
                # Create articles table
                cursor.execute("""
                    CREATE TABLE IF NOT EXISTS articles (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        hash TEXT UNIQUE NOT NULL,
                        title TEXT NOT NULL,
                        link TEXT NOT NULL,
                        source TEXT NOT NULL,
                        published_date TEXT,
                        posted_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                        content_hash TEXT
                    )
                """)
                
                # Create index on hash for fast lookups
                cursor.execute("""
                    CREATE INDEX IF NOT EXISTS idx_articles_hash ON articles(hash)
                """)
                
                # Create index on posted_at for cleanup queries
                cursor.execute("""
                    CREATE INDEX IF NOT EXISTS idx_articles_posted_at ON articles(posted_at)
                """)
                
                conn.commit()
                self.logger.info("Database initialized successfully")
                
        except Exception as e:
            self.logger.error(f"Failed to initialize database: {e}")
            raise
            
    def _generate_article_hash(self, article: Dict) -> str:
        """Generate a unique hash for an article."""
        # Use title, link, and source to create a unique identifier
        content = f"{article.get('title', '')}{article.get('link', '')}{article.get('source', '')}"
        return hashlib.md5(content.encode()).hexdigest()
        
    def is_article_posted(self, article: Dict) -> bool:
        """Check if an article has already been posted."""
        article_hash = self._generate_article_hash(article)
        
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                cursor.execute(
                    "SELECT 1 FROM articles WHERE hash = ? LIMIT 1",
                    (article_hash,)
                )
                return cursor.fetchone() is not None
                
        except Exception as e:
            self.logger.error(f"Error checking if article is posted: {e}")
            return False
            
    def mark_article_posted(self, article: Dict) -> bool:
        """Mark an article as posted in the database."""
        article_hash = self._generate_article_hash(article)
        
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                cursor.execute("""
                    INSERT OR IGNORE INTO articles 
                    (hash, title, link, source, published_date, content_hash)
                    VALUES (?, ?, ?, ?, ?, ?)
                """, (
                    article_hash,
                    article.get('title', ''),
                    article.get('link', ''),
                    article.get('source', ''),
                    article.get('published', ''),
                    article_hash  # Using same hash as content hash for now
                ))
                conn.commit()
                return True
                
        except Exception as e:
            self.logger.error(f"Error marking article as posted: {e}")
            return False
            
    def get_recent_articles(self, hours: int = 24) -> List[Dict]:
        """Get articles posted in the last N hours."""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                cursor.execute("""
                    SELECT title, link, source, published_date, posted_at
                    FROM articles 
                    WHERE posted_at >= datetime('now', '-{} hours')
                    ORDER BY posted_at DESC
                """.format(hours))
                
                articles = []
                for row in cursor.fetchall():
                    articles.append({
                        'title': row[0],
                        'link': row[1],
                        'source': row[2],
                        'published': row[3],
                        'posted_at': row[4]
                    })
                return articles
                
        except Exception as e:
            self.logger.error(f"Error getting recent articles: {e}")
            return []
            
    def get_stats(self) -> Dict:
        """Get database statistics."""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                
                # Total articles
                cursor.execute("SELECT COUNT(*) FROM articles")
                total_articles = cursor.fetchone()[0]
                
                # Articles today
                cursor.execute("""
                    SELECT COUNT(*) FROM articles 
                    WHERE date(posted_at) = date('now')
                """)
                today_articles = cursor.fetchone()[0]
                
                # Articles this week
                cursor.execute("""
                    SELECT COUNT(*) FROM articles 
                    WHERE posted_at >= datetime('now', '-7 days')
                """)
                week_articles = cursor.fetchone()[0]
                
                # Most active sources
                cursor.execute("""
                    SELECT source, COUNT(*) as count 
                    FROM articles 
                    GROUP BY source 
                    ORDER BY count DESC 
                    LIMIT 5
                """)
                top_sources = cursor.fetchall()
                
                return {
                    'total_articles': total_articles,
                    'today_articles': today_articles,
                    'week_articles': week_articles,
                    'top_sources': top_sources
                }
                
        except Exception as e:
            self.logger.error(f"Error getting stats: {e}")
            return {}
            
    def cleanup_old_articles(self, days: int = 30) -> int:
        """Remove articles older than N days."""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                cursor.execute("""
                    DELETE FROM articles 
                    WHERE posted_at < datetime('now', '-{} days')
                """.format(days))
                
                deleted_count = cursor.rowcount
                conn.commit()
                
                if deleted_count > 0:
                    self.logger.info(f"Cleaned up {deleted_count} old articles")
                    
                return deleted_count
                
        except Exception as e:
            self.logger.error(f"Error cleaning up old articles: {e}")
            return 0
            
    def get_article_by_hash(self, article_hash: str) -> Optional[Dict]:
        """Get an article by its hash."""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                cursor.execute("""
                    SELECT title, link, source, published_date, posted_at
                    FROM articles 
                    WHERE hash = ?
                """, (article_hash,))
                
                row = cursor.fetchone()
                if row:
                    return {
                        'title': row[0],
                        'link': row[1],
                        'source': row[2],
                        'published': row[3],
                        'posted_at': row[4]
                    }
                return None
                
        except Exception as e:
            self.logger.error(f"Error getting article by hash: {e}")
            return None
