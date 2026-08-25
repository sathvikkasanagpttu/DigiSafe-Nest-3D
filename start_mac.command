#!/bin/bash
set -e
cd "$(dirname "$0")"
clear
echo ""
echo "🛡️  DIGISAFE NEST — 3D CYBER SAFETY"
echo "======================================"
echo ""
if ! command -v python3 >/dev/null 2>&1; then
  echo "Python 3 is required. Install Python 3 and run this file again."
  read -r -p "Press Enter to close..."
  exit 1
fi
python3 -m venv .venv >/dev/null 2>&1 || true
source .venv/bin/activate
python -m pip install -q --upgrade pip
python -m pip install -q -r backend/requirements.txt
# Open the app automatically after the local server starts.
(sleep 2; open "http://127.0.0.1:5000/#home") &
echo "Server: http://127.0.0.1:5000"
echo "Close this Terminal window to stop the server."
echo ""
python backend/app.py
