#!/usr/bin/env python

# ABSOLUTE FIRST THING - TEST IF THIS FILE IS EXECUTING
print("\n" + "!" * 80)
print("!!! ROOT MAIN.PY IS EXECUTING !!!")
print("!" * 80 + "\n")

import sys
import os
import traceback

# Debug: Print original arguments
print("=" * 60)
print("LibreTranslate Startup - English-Hindi Translation")
print("=" * 60)
print("Original sys.argv:", sys.argv)

# Filter out invalid arguments that might be added by external sources
valid_args = []
skip_next = False
for i, arg in enumerate(sys.argv):
    if skip_next:
        skip_next = False
        continue
    if arg == '--models-dir':
        print(f"Removing invalid argument: {arg}")
        skip_next = True  # Skip the next argument (the value)
        continue
    valid_args.append(arg)

# Update sys.argv with only valid arguments
sys.argv = valid_args
print("Filtered sys.argv:", sys.argv)
print()

# [STEP 1/4] Initialize service with fail-fast
print("[1/4] Initializing service...")
try:
    from libretranslate.init import boot
    # Skip model installation - models should already be installed during Docker build
    boot(load_only=['en', 'hi'], install_models=False)
    print("[OK] Service initialized")
except Exception as e:
    print(f"[ERROR] FATAL: Service initialization failed: {e}")
    traceback.print_exc()
    sys.exit(1)

# [STEP 2/4] Verify Argos models are installed
print("\n[2/4] Verifying Argos models...")
try:
    from argostranslate import translate
    installed_languages = translate.get_installed_languages()
    
    if len(installed_languages) == 0:
        print("[ERROR] FATAL: No Argos models installed!")
        sys.exit(1)
    
    installed_lang_codes = {lang.code for lang in installed_languages}
    print(f"[OK] Found {len(installed_languages)} languages: {sorted(installed_lang_codes)}")
    
    # Verify English and Hindi are available
    if 'en' not in installed_lang_codes or 'hi' not in installed_lang_codes:
        print(f"[ERROR] FATAL: Missing required languages (en/hi). Found: {installed_lang_codes}")
        sys.exit(1)
    
    print("[OK] English and Hindi models verified")
except Exception as e:
    print(f"[ERROR] FATAL: Model verification failed: {e}")
    traceback.print_exc()
    sys.exit(1)

# [STEP 3/4] Pre-load translation models
print("\n[3/4] Pre-loading translation models...")
try:
    # Get English and Hindi language objects
    en_lang = next((lang for lang in installed_languages if lang.code == 'en'), None)
    hi_lang = next((lang for lang in installed_languages if lang.code == 'hi'), None)
    
    if not en_lang:
        print("[ERROR] FATAL: Could not find English language object")
        print(f"  Available languages: {[lang.code for lang in installed_languages]}")
        sys.exit(1)
    
    if not hi_lang:
        print("[ERROR] FATAL: Could not find Hindi language object")
        print(f"  Available languages: {[lang.code for lang in installed_languages]}")
        sys.exit(1)
    
    # Pre-load translations for both directions
    print("Loading English -> Hindi translator...")
    en_to_hi = en_lang.get_translation(hi_lang)
    
    print("Loading Hindi -> English translator...")
    hi_to_en = hi_lang.get_translation(en_lang)
    
    if not en_to_hi:
        print("[ERROR] FATAL: English -> Hindi translation model not available")
        sys.exit(1)
    if not hi_to_en:
        print("[ERROR] FATAL: Hindi -> English translation model not available")
        sys.exit(1)
    
    # Test translations to ensure models work
    print("Testing English -> Hindi translation...")
    test_en_result = en_to_hi.translate("Hello")
    if not test_en_result or test_en_result.strip() == '':
        print("[ERROR] FATAL: Translation returned empty result")
        sys.exit(1)
    print(f"  Test result: 'Hello' -> '{test_en_result}'")
    
    print("Testing Hindi -> English translation...")
    test_hi_result = hi_to_en.translate("नमस्ते")
    if not test_hi_result or test_hi_result.strip() == '':
        print("[ERROR] FATAL: Translation returned empty result")
        sys.exit(1)
    print(f"  Test result: 'नमस्ते' -> '{test_hi_result}'")
    
    print("[OK] Translation models loaded and tested successfully")
except Exception as e:
    print(f"[ERROR] FATAL: Model pre-loading failed: {e}")
    traceback.print_exc()
    sys.exit(1)

# [STEP 4/4] Start Flask application
print("\n[4/4] Starting Flask application...")
print("=" * 60)
print("[OK] Pre-flight checks passed!")
print("[OK] Translation models verified and ready")
print("=" * 60)
print()
print("Note: Application will be marked READY after Flask initialization completes")
print("      No requests will be accepted until models are fully loaded")
print()

from libretranslate import main

if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        print(f"[ERROR] FATAL: Flask application failed to start: {e}")
        traceback.print_exc()
        sys.exit(1)
