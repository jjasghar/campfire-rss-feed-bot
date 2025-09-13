"""
Configuration management for the Campfire RSS Feed Bot.
"""

import os
import toml
from typing import Dict, List, Optional


class Config:
    """Configuration manager for the bot."""
    
    def __init__(self, config_file: str = "config.toml"):
        self.config_file = config_file
        self.config = self._load_config()
        self._load_environment_variables()
        
    def _load_config(self) -> Dict:
        """Load configuration from TOML file."""
        if os.path.exists(self.config_file):
            try:
                with open(self.config_file, 'r') as f:
                    return toml.load(f)
            except Exception as e:
                print(f"Error loading config file: {e}")
                return {}
        else:
            print(f"Config file {self.config_file} not found. Using defaults.")
            return {}
            
    def _load_environment_variables(self):
        """Load configuration from environment variables."""
        # Campfire settings
        self.campfire_base_url = os.getenv('CAMPFIRE_BASE_URL', 'https://fire.asgharlabs.io')
        self.campfire_room_id = os.getenv('CAMPFIRE_ROOM_ID', '1')
        self.campfire_room_hash = os.getenv('CAMPFIRE_ROOM_HASH', '3-NbIw5slbr7Nw')
        
        # Bot settings
        self.bot_name = os.getenv('BOT_NAME', 'RSSBot')
        self.check_interval = int(os.getenv('CHECK_INTERVAL', '300'))  # 5 minutes
        
        # URL shortening
        self.bitly_access_token = os.getenv('BITLY_ACCESS_TOKEN', '')
        
        # RSS feeds
        self.feeds = self._get_feeds()
        
        # Bot messages
        self.startup_message = self._get_startup_message()
        self.goodbye_message = self._get_goodbye_message()
        
    def _get_feeds(self) -> Dict[str, str]:
        """Get RSS feeds from config or use defaults."""
        if 'feeds' in self.config:
            return self.config['feeds']
        else:
            # Default news feeds
            return {
                "CNN": "http://rss.cnn.com/rss/edition.rss",
                "BBC News": "http://feeds.bbci.co.uk/news/rss.xml",
                "Reuters Breaking": "https://feeds.reuters.com/reuters/breakingNews",
                "AP Breaking News": "https://feeds.apnews.com/rss/apf-breakingnews",
                "Reuters World": "https://feeds.reuters.com/reuters/worldNews",
                "Sky News": "https://feeds.skynews.com/feeds/rss/world.xml",
                "NPR News": "https://feeds.npr.org/1001/rss.xml",
                "CBS News": "https://www.cbsnews.com/latest/rss/main",
                "ABC News": "https://abcnews.go.com/abcnews/topstories",
                "Al Jazeera": "https://www.aljazeera.com/xml/rss/all.xml"
            }
            
    def _get_startup_message(self) -> str:
        """Get startup message with template variables."""
        if 'bot' in self.config and 'startup_message' in self.config['bot']:
            template = self.config['bot']['startup_message']
        else:
            template = "🤖 RSS News Bot online! Monitoring {feeds_count} news feeds every {check_interval} seconds. Breaking news marked with 🚨"
            
        return template.format(
            feeds_count=len(self.feeds),
            check_interval=self.check_interval
        )
        
    def _get_goodbye_message(self) -> str:
        """Get goodbye message."""
        if 'bot' in self.config and 'goodbye_message' in self.config['bot']:
            return self.config['bot']['goodbye_message']
        else:
            return "📰 RSS News Bot signing off! Thanks for staying informed. Goodbye! 👋"
            
    def get_startup_message(self) -> str:
        """Get the startup message."""
        return self.startup_message
        
    def get_goodbye_message(self) -> str:
        """Get the goodbye message."""
        return self.goodbye_message
        
    def add_feed(self, name: str, url: str) -> bool:
        """Add a new RSS feed."""
        try:
            self.feeds[name] = url
            self._save_config()
            return True
        except Exception:
            return False
            
    def remove_feed(self, name: str) -> bool:
        """Remove an RSS feed."""
        try:
            if name in self.feeds:
                del self.feeds[name]
                self._save_config()
                return True
            return False
        except Exception:
            return False
            
    def _save_config(self):
        """Save current configuration to file."""
        try:
            config_data = {
                'campfire': {
                    'base_url': self.campfire_base_url,
                    'room_id': self.campfire_room_id,
                    'room_hash': self.campfire_room_hash
                },
                'bot': {
                    'name': self.bot_name,
                    'check_interval': self.check_interval,
                    'startup_message': self.startup_message,
                    'goodbye_message': self.goodbye_message
                },
                'feeds': self.feeds,
                'bitly': {
                    'access_token': self.bitly_access_token
                }
            }
            
            with open(self.config_file, 'w') as f:
                toml.dump(config_data, f)
        except Exception as e:
            print(f"Error saving config: {e}")
