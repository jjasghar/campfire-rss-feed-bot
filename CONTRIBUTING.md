# Contributing to Campfire RSS Feed Bot

Thank you for your interest in contributing to the Campfire RSS Feed Bot! This document provides guidelines and information for contributors.

## How to Contribute

### Reporting Issues

If you find a bug or have a feature request, please:

1. Check if the issue already exists in the [Issues](https://github.com/jjasghar/campfire-rss-feed-bot/issues) section
2. Create a new issue with:
   - Clear, descriptive title
   - Detailed description of the problem or feature request
   - Steps to reproduce (for bugs)
   - Expected vs actual behavior
   - Environment details (OS, Python version, etc.)

### Submitting Pull Requests

1. Fork the repository
2. Create a feature branch: `git checkout -b feature/your-feature-name`
3. Make your changes
4. Add tests if applicable
5. Update documentation if needed
6. Commit your changes: `git commit -m "Add: descriptive commit message"`
7. Push to your fork: `git push origin feature/your-feature-name`
8. Create a Pull Request

## Development Setup

### Prerequisites

- Python 3.8 or higher
- Git

### Setup

1. Clone your fork:
   ```bash
   git clone https://github.com/yourusername/campfire-rss-feed-bot.git
   cd campfire-rss-feed-bot
   ```

2. Create a virtual environment:
   ```bash
   python3 -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

4. Copy configuration template:
   ```bash
   cp config.toml.example config.toml
   ```

5. Edit `config.toml` with your Campfire room details

## Code Style

- Follow PEP 8 Python style guidelines
- Use meaningful variable and function names
- Add docstrings to functions and classes
- Keep functions focused and small
- Add type hints where appropriate

## Testing

Before submitting a PR, please:

1. Test your changes thoroughly
2. Ensure the bot runs without errors
3. Test with different RSS feeds
4. Verify database operations work correctly
5. Check that configuration changes are handled properly

## Areas for Contribution

- **New RSS Feeds**: Add support for additional news sources
- **Features**: New functionality like different message formats, filters, etc.
- **Bug Fixes**: Fix issues with existing functionality
- **Documentation**: Improve README, add examples, etc.
- **Performance**: Optimize database queries, reduce memory usage
- **Testing**: Add unit tests, integration tests
- **Error Handling**: Improve error messages and recovery

## Commit Message Guidelines

Use clear, descriptive commit messages:

- `Add: feature description` - for new features
- `Fix: bug description` - for bug fixes
- `Update: what was updated` - for updates
- `Remove: what was removed` - for removals
- `Docs: documentation changes` - for documentation updates

## Questions?

If you have questions about contributing, feel free to:

- Open an issue with the "question" label
- Contact the maintainer

Thank you for contributing! 🎉
