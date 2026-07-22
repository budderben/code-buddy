#!/usr/bin/env bash
# setup.sh - Installer script for code-Buddy

set -e

echo "=========================================="
echo "      code-Buddy Installation Script      "
echo "=========================================="

# Check Python version
if ! command -v python3 &> /dev/null; then
    echo "[Error] python3 is required but not installed."
    exit 1
fi

PYTHON_VERSION=$(python3 -c 'import sys; print(f"{sys.version_info.major}.{sys.version_info.minor}")')
echo "[+] Detected Python version: $PYTHON_VERSION"

# Create virtual environment if it doesn't exist
if [ ! -d "venv" ]; then
    echo "[+] Creating virtual environment in ./venv..."
    python3 -m venv venv
else
    echo "[+] Virtual environment already exists."
fi

# Activate virtual environment
source venv/bin/activate

echo "[+] Upgrading pip..."
pip install --upgrade pip

echo "[+] Installing dependencies from requirements.txt..."
pip install -r requirements.txt

# Create asset directories if missing
mkdir -p assets/animations assets/avatars assets/icons assets/sounds assets/themes
mkdir -p database docs plugins/examples

echo ""
echo "=========================================="
echo " Setup Complete!"
echo " To run code-Buddy:"
echo "   source venv/bin/activate"
echo "   python3 main.py"
echo "=========================================="
