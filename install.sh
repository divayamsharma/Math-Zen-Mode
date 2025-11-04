#!/bin/bash
# Installation script for Zen Mode Application

set -e

echo "================================"
echo "Zen Mode Application - Installer"
echo "================================"
echo ""

# Check if Python is installed
echo "Checking Python installation..."
if ! command -v python3 &> /dev/null; then
    echo "✗ Python 3 is not installed"
    echo "Please install Python 3.8 or later"
    exit 1
fi

PYTHON_VERSION=$(python3 --version | awk '{print $2}')
echo "✓ Python $PYTHON_VERSION found"

# Check if Homebrew is installed (macOS)
if [[ "$OSTYPE" == "darwin"* ]]; then
    if ! command -v brew &> /dev/null; then
        echo "✗ Homebrew is not installed"
        echo "Please install Homebrew from https://brew.sh"
        exit 1
    fi
    echo "✓ Homebrew found"
fi

echo ""
echo "Installing system dependencies..."

# Install mpv
if ! command -v mpv &> /dev/null; then
    echo "Installing mpv..."
    if [[ "$OSTYPE" == "darwin"* ]]; then
        brew install mpv
    else
        echo "Please install mpv manually:"
        echo "  Ubuntu/Debian: sudo apt-get install mpv"
        echo "  Fedora: sudo dnf install mpv"
        echo "  Arch: sudo pacman -S mpv"
    fi
    echo "✓ mpv installed"
else
    echo "✓ mpv already installed"
fi

# Install yt-dlp
if ! command -v yt-dlp &> /dev/null; then
    echo "Installing yt-dlp..."
    if [[ "$OSTYPE" == "darwin"* ]]; then
        brew install yt-dlp
    else
        pip install yt-dlp
    fi
    echo "✓ yt-dlp installed"
else
    echo "✓ yt-dlp already installed"
fi

echo ""
echo "Installing Python dependencies..."

# Create virtual environment (optional but recommended)
read -p "Create a Python virtual environment? (y/n) " -n 1 -r
echo
if [[ $REPLY =~ ^[Yy]$ ]]; then
    echo "Creating virtual environment..."
    python3 -m venv venv
    source venv/bin/activate
    echo "✓ Virtual environment created"
fi

# Install Python packages
echo "Installing Python packages..."
pip install --upgrade pip
pip install -r requirements.txt
echo "✓ Python packages installed"

echo ""
echo "Creating application directories..."
mkdir -p ~/.zen-mode
echo "✓ Application directories created"

echo ""
echo "Making scripts executable..."
chmod +x main.py
chmod +x test_app.py
chmod +x install.sh
echo "✓ Scripts are executable"

echo ""
echo "================================"
echo "Installation Complete!"
echo "================================"
echo ""
echo "Next steps:"
echo "1. Run tests: python test_app.py"
echo "2. Start application: python main.py"
echo "3. Or test immediately: python test_app.py zen"
echo ""
echo "For more information, see:"
echo "  - README.md - Full documentation"
echo "  - QUICKSTART.md - Quick start guide"
echo ""
