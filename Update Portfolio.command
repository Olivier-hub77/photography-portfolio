#!/bin/bash

# ── Move to the folder where this script lives ──────────────
cd "$(dirname "$0")"

echo ""
echo "📷  Photography Portfolio — Updating config..."
echo "══════════════════════════════════════════════"

# ── Check Python is available ───────────────────────────────
if ! command -v python3 &>/dev/null; then
    echo ""
    echo "❌  Python 3 not found."
    echo "    Please install it from https://www.python.org/downloads/"
    echo ""
    read -p "Press Enter to close..."
    exit 1
fi

# ── Check Pillow is installed ────────────────────────────────
if ! python3 -c "import PIL" &>/dev/null; then
    echo ""
    echo "⚙️   Pillow not found — installing it now..."
    pip3 install Pillow --quiet
fi

# ── Run the config generator ─────────────────────────────────
python3 generate-config.py

echo ""
read -p "Press Enter to close this window..."
