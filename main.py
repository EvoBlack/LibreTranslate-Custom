import sys

# Debug: Print original arguments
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

# Ensure models are properly loaded before starting
print("Pre-loading English-Hindi models...")
try:
    from libretranslate.init import boot
    boot(load_only=['en', 'hi'], install_models=False)
    print("English-Hindi models pre-loaded successfully")
    
    # Additional verification
    from argostranslate import translate
    installed_languages = [str(lang) for lang in translate.get_installed_languages()]
    print(f"Verified installed languages: {installed_languages}")
    
    # Wait a bit more to ensure everything is ready
    import time
    print("Waiting 5 seconds for models to fully initialize...")
    time.sleep(5)
    print("Models initialization complete!")
    
except Exception as e:
    print(f"Model pre-loading warning: {e}")

from libretranslate import main

if __name__ == "__main__":
    print("Starting LibreTranslate application...")
    main()
