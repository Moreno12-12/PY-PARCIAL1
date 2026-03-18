"""Launch the Flask application.

Run:
    python run.py

This loads the app from src/app.py.
"""

import os
import sys

# Ensure the `src/` package is discoverable when running from the repository root.
ROOT = os.path.dirname(__file__)
sys.path.insert(0, os.path.join(ROOT, "src"))

from app import app

if __name__ == "__main__":
    app.run(debug=True)
