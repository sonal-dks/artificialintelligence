#!/usr/bin/env python3
"""
Run the Phase 7 API server.

Usage:
  python phase_7_ui/run_api.py

Then open http://localhost:5001/health to verify (port 5001; use FLASK_PORT to override).
For the React app, run: cd phase_7_ui/app && npm run dev
The app proxies /api to this server.
"""

import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

# Load .env for GROQ_API_KEY
try:
    from dotenv import load_dotenv
    load_dotenv(PROJECT_ROOT / ".env")
except ImportError:
    pass

import os

from phase_7_ui.api.server import app

if __name__ == "__main__":
    port = int(os.environ.get("FLASK_PORT", "5001"))
    app.run(host="0.0.0.0", port=port, debug=False)
