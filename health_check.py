#!/usr/bin/env python3
"""
Health check script for LibreTranslate
Ensures all models are loaded and service is ready
"""
import sys
import os

# Add the current directory to Python path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

def check_models():
    """Check if all required models are loaded"""
    try:
        from argostranslate import translate
        languages = translate.get_installed_languages()
        print(f"Installed languages: {[str(lang) for lang in languages]}")
        
        # Check for English and Hindi
        has_en = any(lang.code == 'en' for lang in languages)
        has_hi = any(lang.code == 'hi' for lang in languages)
        
        print(f"English available: {has_en}")
        print(f"Hindi available: {has_hi}")
        
        # Check for Marathi via HF adapter
        try:
            from libretranslate.hf_adapter import _MODEL_DIR
            has_mr = _MODEL_DIR.exists()
            print(f"Marathi model directory exists: {has_mr}")
            if has_mr:
                print(f"Marathi model path: {_MODEL_DIR}")
        except Exception as e:
            print(f"Marathi model check failed: {e}")
            has_mr = False
        
        return has_en and has_hi and has_mr
    except Exception as e:
        print(f"Model check failed: {e}")
        return False

def check_service():
    """Check if the service can start"""
    try:
        from libretranslate.app import create_app
        from libretranslate.main import get_args
        
        # Get arguments
        args = get_args()
        
        # Create app
        app = create_app(args)
        
        print("Service can be created successfully")
        return True
    except Exception as e:
        print(f"Service check failed: {e}")
        return False

if __name__ == "__main__":
    print("=== LibreTranslate Health Check ===")
    
    models_ok = check_models()
    service_ok = check_service()
    
    if models_ok and service_ok:
        print("✅ All checks passed - service is ready")
        sys.exit(0)
    else:
        print("❌ Health check failed")
        sys.exit(1)
