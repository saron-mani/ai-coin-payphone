#!/usr/bin/env bash
set -e

echo "==> Installing Raspberry Pi system dependencies..."
sudo apt update
sudo apt install -y \
    python3-venv python3-dev \
    portaudio19-dev flac mpg321 \
    pipewire pipewire-pulse wireplumber \
    bluez liblgpio-dev swig

echo "==> Creating Python virtual environment (ai_booth_env)..."
python3 -m venv ai_booth_env
source ai_booth_env/bin/activate

echo "==> Installing Python packages..."
pip install --upgrade pip
pip install -r requirements.txt

if [ ! -f .env ]; then
    cp .env.example .env
    echo "==> Created .env from .env.example. Remember to add your GROQ_API_KEY!"
fi

echo "==> Setup complete! Run ./scripts/run_booth.sh to start the AI Coin Payphone."
