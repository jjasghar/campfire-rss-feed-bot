# 🤖 Campfire RSS Feed Bot

A Python bot that monitors RSS feeds from major news sources and posts **only new articles** to your Campfire chat room. Features intelligent duplicate detection, breaking news alerts, URL shortening, and comprehensive logging.

## ✨ Features

* 🔥 **Direct Campfire Integration** - Posts directly to your Campfire room using the API
* 📰 **Smart RSS Monitoring** - Monitors 10+ major news sources (CNN, BBC, Reuters, AP, etc.)
* 🆕 **Duplicate Prevention** - SQLite database tracks posted articles to prevent duplicates
* 🔗 **URL Shortening** - Optional Bit.ly integration for cleaner links
* ⚡ **Real-time Monitoring** - Configurable check intervals (default: 5 minutes)
* 🚨 **Breaking News Detection** - Automatically marks urgent stories with 🚨 emoji
* 📝 **Comprehensive Logging** - Both console and file logging with rotation
* 🛡️ **Robust Error Handling** - Graceful handling of network issues and API failures
* ⚙️ **Easy Configuration** - TOML config files or environment variables
* 🗄️ **Database Management** - Automatic cleanup of old articles (30+ days)

## Quick Start

### 1. Clone the Repository

```bash
git clone https://github.com/jjasghar/campfire-rss-feed-bot.git
cd campfire-rss-feed-bot
```

### 2. Run Setup Script

```bash
./setup.sh
```

This will:
* Create a Python virtual environment
* Install all dependencies
* Set up configuration templates

### 3. Configure the Bot

Edit `config.toml` and update your Campfire room details:

```toml
[campfire]
base_url = "https://campfire.example.com"
room_id = "1"
room_hash = "3-NbIwFAKE2123"
```

Or set environment variables:

```bash
export CAMPFIRE_BASE_URL="https://campfire.example.com"
export CAMPFIRE_ROOM_ID="1"
export CAMPFIRE_ROOM_HASH="3-EVENMOREFAKE"
```

### 4. Run the Bot

```bash
source venv/bin/activate
python main.py
```

## RSS Feeds

The bot monitors **10 major news sources** including breaking news feeds:

* **CNN**: General news feed
* **BBC News**: UK and world news
* **Reuters Breaking**: Breaking news and analysis
* **AP Breaking News**: Associated Press breaking news
* **Reuters World**: World news coverage
* **Sky News**: UK breaking news
* **NPR News**: US public radio news
* **CBS News**: US television news
* **ABC News**: US television news
* **Al Jazeera**: International news

### 🚨 Breaking News Detection

Articles containing keywords like "BREAKING", "URGENT", "ALERT", "DEVELOPING", etc. are automatically marked with a 🚨 emoji for quick identification.

### 🗄️ Duplicate Prevention

The bot uses a SQLite database to track all posted articles, ensuring you never see the same article twice. The database:
- Stores article hashes based on title, link, and source
- Automatically cleans up articles older than 30 days
- Provides statistics on posted articles
- Handles database migrations automatically

## Message Format

The bot posts articles in this format:

```
🚨 **CNN**: Breaking: Major News Story Here
🔗 https://bit.ly/abc123
📅 2024-01-15 14:30 UTC
```

- 🚨 appears for breaking news
- **Source** in bold
- Shortened URL (if Bit.ly is configured)
- Publication timestamp

## Project Structure

```
campfire-rss-feed-bot/
├── main.py              # Main bot orchestrator
├── config.py            # Configuration management
├── campfire_client.py   # Campfire API communication
├── rss_monitor.py       # RSS feed parsing and monitoring
├── database.py          # SQLite database for tracking articles
├── url_shortener.py     # Bit.ly URL shortening
├── requirements.txt     # Python dependencies
├── config.toml.example # Configuration template
├── example.env         # Environment variables template
├── setup.sh            # Setup script
├── test_bot.py         # Test script (no Campfire posting)
├── CONTRIBUTING.md     # Contribution guidelines
├── .gitignore          # Git ignore rules
├── LICENSE             # MIT License
└── README.md           # This file
```

## Logging

The bot logs to both console and a file (`campfire_rss_bot.log`). Log levels include:

* **INFO**: Normal operation, new articles, connections
* **WARNING**: Non-critical issues, URL shortening failures
* **ERROR**: Critical errors, connection failures

## Error Handling

The bot includes robust error handling:

* **Campfire API Errors**: Logs errors and continues operation
* **RSS Parse Errors**: Continues with other feeds
* **Bit.ly API Failures**: Falls back to original URLs
* **Network Issues**: Retries with backoff

## Testing

Before running the bot, you can test RSS feed connectivity without posting to Campfire:

```bash
# Test RSS feeds and database functionality
python test_bot.py
```

This will:
- Test all configured RSS feeds
- Show how many new articles are found
- Display database statistics
- **Not post anything to Campfire**

## Development

### Adding New RSS Feeds

Edit `config.toml` and add to the `[feeds]` section:

```toml
[feeds]
"New Feed" = "https://example.com/rss.xml"
```

### Customizing Message Format

The message format can be customized in the `format_announcement` method in `main.py`.

### Running in Production

For production deployment:

1. Use a process manager like `systemd` or `supervisor`
2. Configure log rotation
3. Set up monitoring and alerts
4. Run as a service user

Example systemd service file:

```ini
[Unit]
Description=Campfire RSS Feed Bot
After=network.target

[Service]
Type=simple
User=rssbot
WorkingDirectory=/opt/campfire-rss-bot
ExecStart=/opt/campfire-rss-bot/venv/bin/python main.py
Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target
```

## Troubleshooting

### Bot doesn't post to Campfire

* Check Campfire room details (base URL, room ID, room hash)
* Verify the room URL is accessible
* Check logs for API errors

### No feed updates posted

* Verify RSS feed URLs are accessible
* Check feed update frequency (some feeds update infrequently)
* Review logs for parsing errors

### URL shortening not working

* Verify Bit.ly access token is correct
* Check Bit.ly API rate limits
* Bot will fall back to original URLs if shortening fails

## License

This project is open source under the MIT License. Feel free to modify and distribute.

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests if applicable
5. Submit a pull request

## Support

For issues and questions:

1. Check the logs (`campfire_rss_bot.log`)
2. Review this README
3. Open an issue on the repository

## Acknowledgments

Inspired by the [IRC RSS Feed Bot](https://github.com/jjasghar/irc-rss-feed-bot) and adapted for Campfire chat.
