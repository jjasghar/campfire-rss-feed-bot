"""
URL Shortener
Handles URL shortening using Bit.ly API.
"""

import aiohttp
import asyncio
import logging
from typing import Optional, Dict


class URLShortener:
    """Handles URL shortening using Bit.ly API."""
    
    def __init__(self, config):
        self.config = config
        self.access_token = config.bitly_access_token
        self.logger = logging.getLogger(__name__)
        self.api_url = "https://api-ssl.bitly.com/v4/shorten"
        
    async def shorten_url(self, url: str) -> Optional[str]:
        """Shorten a URL using Bit.ly API."""
        if not self.access_token:
            self.logger.debug("No Bit.ly access token configured, skipping URL shortening")
            return None
            
        if not url or not url.startswith(('http://', 'https://')):
            self.logger.warning(f"Invalid URL for shortening: {url}")
            return None
            
        try:
            headers = {
                'Authorization': f'Bearer {self.access_token}',
                'Content-Type': 'application/json'
            }
            
            data = {
                'long_url': url
            }
            
            async with aiohttp.ClientSession() as session:
                async with session.post(
                    self.api_url,
                    headers=headers,
                    json=data,
                    timeout=10
                ) as response:
                    if response.status == 200:
                        result = await response.json()
                        short_url = result.get('link')
                        if short_url:
                            self.logger.debug(f"Shortened URL: {url} -> {short_url}")
                            return short_url
                        else:
                            self.logger.warning(f"No shortened URL in response: {result}")
                            return None
                    else:
                        error_text = await response.text()
                        self.logger.warning(f"Bit.ly API error {response.status}: {error_text}")
                        return None
                        
        except asyncio.TimeoutError:
            self.logger.warning("Bit.ly API timeout")
            return None
        except Exception as e:
            self.logger.warning(f"Error shortening URL: {e}")
            return None
            
    async def get_usage_stats(self) -> Optional[Dict]:
        """Get Bit.ly usage statistics."""
        if not self.access_token:
            return None
            
        try:
            headers = {
                'Authorization': f'Bearer {self.access_token}'
            }
            
            async with aiohttp.ClientSession() as session:
                async with session.get(
                    'https://api-ssl.bitly.com/v4/user',
                    headers=headers,
                    timeout=10
                ) as response:
                    if response.status == 200:
                        return await response.json()
                    else:
                        self.logger.warning(f"Failed to get Bit.ly stats: {response.status}")
                        return None
                        
        except Exception as e:
            self.logger.warning(f"Error getting Bit.ly stats: {e}")
            return None
