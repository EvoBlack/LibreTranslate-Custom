#!/bin/bash
set -e  # Exit on any error

echo "=========================================="
echo "LibreTranslate Startup Safety Checks"
echo "=========================================="

# Check if Python is available
if ! command -v python &> /dev/null; then
    echo "✗ ERROR: Python not found!"
    exit 1
fi
echo "✓ Python available"

# Check if main.py exists
if [ ! -f "main.py" ]; then
    echo "✗ ERROR: main.py not found!"
    exit 1
fi
echo "✓ main.py found"

# Verify Argos models are installed
echo ""
echo "Verifying Argos models..."
python -c "
from argostranslate import translate
import sys

try:
    langs = translate.get_installed_languages()
    codes = {lang.code for lang in langs}
    
    if len(langs) == 0:
        print('✗ ERROR: No Argos models installed!')
        print('  Please run: python scripts/install_models.py --load_only_lang_codes en,hi')
        sys.exit(1)
    
    if 'en' not in codes or 'hi' not in codes:
        print(f'✗ ERROR: Missing required languages (en/hi). Found: {codes}')
        sys.exit(1)
    
    print(f'✓ Found {len(langs)} languages: {sorted(codes)}')
    print('✓ English and Hindi models verified')
except Exception as e:
    print(f'✗ ERROR: Failed to verify models: {e}')
    sys.exit(1)
"

if [ $? -ne 0 ]; then
    echo "✗ Model verification failed!"
    exit 1
fi

# All checks passed
echo ""
echo "=========================================="
echo "✓ All safety checks passed!"
echo "=========================================="
echo "Starting LibreTranslate..."
echo ""

# Start the application with all arguments passed to this script
exec python main.py "$@"

