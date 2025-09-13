#!/bin/bash

# Campfire RSS Feed Bot Setup Script

echo "🤖 Setting up Campfire RSS Feed Bot..."

# Check if Python 3.8+ is installed
python_version=$(python3 -c 'import sys; print(".".join(map(str, sys.version_info[:2])))')
required_version="3.8"

if [ "$(printf '%s\n' "$required_version" "$python_version" | sort -V | head -n1)" != "$required_version" ]; then
    echo "❌ Python 3.8 or higher is required. Found: $python_version"
    exit 1
fi

echo "✅ Python version check passed: $python_version"

# Create virtual environment
echo "📦 Creating virtual environment..."
python3 -m venv venv

# Activate virtual environment
echo "🔧 Activating virtual environment..."
source venv/bin/activate

# Upgrade pip
echo "⬆️ Upgrading pip..."
pip install --upgrade pip

# Install dependencies
echo "📚 Installing dependencies..."
pip install -r requirements.txt

# Create config file from example
if [ ! -f "config.toml" ]; then
    echo "⚙️ Creating configuration file..."
    cp config.toml.example config.toml
    echo "📝 Please edit config.toml with your Campfire room details"
else
    echo "✅ Configuration file already exists"
fi

# Create .env file from example
if [ ! -f ".env" ]; then
    echo "🔐 Creating environment file..."
    cp example.env .env
    echo "📝 Please edit .env with your configuration"
else
    echo "✅ Environment file already exists"
fi

echo ""
echo "🎉 Setup complete!"
echo ""
echo "Next steps:"
echo "1. Edit config.toml with your Campfire room details"
echo "2. Edit .env with your configuration (optional)"
echo "3. Run the bot: source venv/bin/activate && python main.py"
echo ""
echo "For help, see README.md"
