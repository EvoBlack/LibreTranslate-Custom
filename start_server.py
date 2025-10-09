#!/usr/bin/env python3
"""
Startup script for LibreTranslate on Render
Handles free tier spin-down and keeps service alive
"""
import os
import sys
import time
import threading
import requests
from pathlib import Path

def keep_alive():
    """Keep the service alive by pinging itself every 5 minutes"""
    while True:
        try:
            time.sleep(300)  # Wait 5 minutes
            # Ping the health endpoint to keep service alive
            response = requests.get("http://localhost:5000/health", timeout=10)
            print(f"Keep-alive ping: {response.status_code}")
        except Exception as e:
            print(f"Keep-alive ping failed: {e}")

def main():
    print("Starting LibreTranslate server...")
    
    # Start keep-alive thread for free tier
    if os.environ.get('RENDER') == 'true':  # Only on Render
        keep_alive_thread = threading.Thread(target=keep_alive, daemon=True)
        keep_alive_thread.start()
        print("Keep-alive thread started for Render free tier")
    
    # Set up arguments for LibreTranslate
    import sys
    sys.argv = ['main.py', '--host', '0.0.0.0', '--port', os.environ.get('PORT', '5000'), '--load-only', 'en,hi,mr', '--threads', '4']
    
    # Import and run the main application
    from libretranslate.main import main as libretranslate_main
    libretranslate_main()

if __name__ == "__main__":
    main()
