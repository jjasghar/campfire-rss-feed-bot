"""
Campfire Client
Handles communication with Campfire API for sending messages.
"""

import aiohttp
import asyncio
import logging
from typing import Optional


class CampfireClient:
    """Client for interacting with Campfire API."""
    
    def __init__(self, config):
        self.config = config
        self.base_url = config.campfire_base_url
        self.room_id = config.campfire_room_id
        self.room_hash = config.campfire_room_hash
        self.logger = logging.getLogger(__name__)
        
    def _get_message_url(self) -> str:
        """Get the full URL for sending messages to the room."""
        return f"{self.base_url}/rooms/{self.room_id}/{self.room_hash}/messages"
        
    async def test_connection(self) -> bool:
        """Test the connection to Campfire."""
        try:
            test_message = "🤖 RSS Bot connection test - if you see this, the bot is working!"
            success = await self.send_message(test_message)
            if success:
                self.logger.info("Successfully connected to Campfire")
            return success
        except Exception as e:
            self.logger.error(f"Failed to connect to Campfire: {e}")
            return False
            
    async def send_message(self, message: str) -> bool:
        """Send a message to the Campfire room."""
        url = self._get_message_url()
        
        try:
            async with aiohttp.ClientSession() as session:
                async with session.post(
                    url,
                    data=message,
                    headers={'Content-Type': 'text/plain'}
                ) as response:
                    if response.status in [200, 201]:
                        self.logger.debug(f"Message sent successfully: {message[:50]}...")
                        return True
                    else:
                        self.logger.error(f"Failed to send message. Status: {response.status}")
                        response_text = await response.text()
                        self.logger.error(f"Response: {response_text}")
                        return False
                        
        except aiohttp.ClientError as e:
            self.logger.error(f"Network error sending message: {e}")
            return False
        except Exception as e:
            self.logger.error(f"Unexpected error sending message: {e}")
            return False
            
    async def send_announcement(self, message: str) -> bool:
        """Send an announcement message with special formatting."""
        formatted_message = f"📢 {message}"
        return await self.send_message(formatted_message)
        
    async def send_status(self, status_info: str) -> bool:
        """Send status information."""
        formatted_message = f"ℹ️ **Bot Status**: {status_info}"
        return await self.send_message(formatted_message)
