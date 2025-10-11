#!/usr/bin/env python
"""
Verify that Argos translation models are installed and working.
Used during Docker build to fail-fast if models are broken.
"""
import sys

def verify_models(required_languages=None):
    """Verify Argos models are installed and can translate."""
    if required_languages is None:
        required_languages = {'en', 'hi'}
    
    try:
        from argostranslate import translate
        
        print('Loading installed languages...')
        langs = translate.get_installed_languages()
        
        if len(langs) == 0:
            print('[ERROR] FATAL: No languages installed!')
            return False
        
        codes = {lang.code for lang in langs}
        print(f'[OK] Found {len(langs)} languages: {sorted(codes)}')
        
        # Check for required languages
        missing = required_languages - codes
        if missing:
            print(f'[ERROR] FATAL: Missing required languages: {missing}')
            print(f'  Found: {codes}')
            return False
        
        print(f'[OK] Required languages present: {required_languages}')
        
        # Test translation (en -> hi)
        if 'en' in codes and 'hi' in codes:
            en = next(l for l in langs if l.code == 'en')
            hi = next(l for l in langs if l.code == 'hi')
            
            en_to_hi = en.get_translation(hi)
            if not en_to_hi:
                print('[ERROR] FATAL: No en->hi translation available')
                return False
            
            print('Testing en->hi translation...')
            test_result = en_to_hi.translate('Hello')
            print(f'  "Hello" -> "{test_result}"')
            
            if not test_result or test_result.strip() == '':
                print('[ERROR] FATAL: Translation returned empty result')
                return False
            
            print('[OK] Translation test passed!')
        
        print('[OK] All model verification passed!')
        return True
        
    except Exception as e:
        print(f'[ERROR] FATAL: Model verification failed with exception:')
        print(f'  {type(e).__name__}: {e}')
        import traceback
        traceback.print_exc()
        return False

if __name__ == '__main__':
    # Allow passing required languages as arguments
    if len(sys.argv) > 1:
        required = set(sys.argv[1:])
    else:
        required = {'en', 'hi'}
    
    success = verify_models(required)
    sys.exit(0 if success else 1)

