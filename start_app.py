#!/usr/bin/env python3
"""
Simple startup script for LibreTranslate
Ensures clean argument parsing
"""
import sys
import os

# Clear any existing arguments and set our own
sys.argv = ['start_app.py', '--host', '0.0.0.0', '--port', os.environ.get('PORT', '5000'), '--load-only', 'en,hi,mr', '--threads', '4']

# Import and run LibreTranslate
from libretranslate.main import main

if __name__ == "__main__":
    main()
