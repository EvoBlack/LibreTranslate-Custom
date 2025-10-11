#!/usr/bin/env python
"""Test script to run LibreTranslate locally and verify it works."""
import sys
import os

# Set UTF-8 encoding for Windows
if sys.platform == 'win32':
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8')

print("=" * 60)
print("Testing LibreTranslate Locally")
print("=" * 60)

# Test 1: Import check
print("\n[TEST 1] Importing libretranslate...")
try:
    import libretranslate
    print("✓ LibreTranslate imported successfully")
except Exception as e:
    print(f"✗ Failed to import: {e}")
    sys.exit(1)

# Test 2: Check Argos models
print("\n[TEST 2] Checking Argos models...")
try:
    from argostranslate import translate
    langs = translate.get_installed_languages()
    codes = [lang.code for lang in langs]
    print(f"✓ Found {len(langs)} languages: {codes}")
    
    if 'en' not in codes or 'hi' not in codes:
        print(f"✗ Missing en or hi. Please install models.")
        sys.exit(1)
    print("✓ English and Hindi models present")
except Exception as e:
    print(f"✗ Model check failed: {e}")
    sys.exit(1)

# Test 3: Test translation
print("\n[TEST 3] Testing translation...")
try:
    en = next(l for l in langs if l.code == 'en')
    hi = next(l for l in langs if l.code == 'hi')
    en_to_hi = en.get_translation(hi)
    
    result = en_to_hi.translate("Hello")
    print(f"✓ Translation: 'Hello' → '{result}'")
except Exception as e:
    print(f"✗ Translation failed: {e}")
    sys.exit(1)

print("\n" + "=" * 60)
print("✓ All tests passed! Ready to start the server.")
print("=" * 60)
print("\nStarting server on http://127.0.0.1:5000")
print("Press Ctrl+C to stop")
print()

# Now start the actual server
os.system("venv\\Scripts\\python.exe main.py --host 127.0.0.1 --port 5000 --load-only en,hi")

