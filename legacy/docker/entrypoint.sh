#!/bin/sh
set -e

echo "=========================================="
echo "LibreTranslate Startup - Docker Entrypoint"
echo "=========================================="

echo "--- Environment Variables ---"
printenv | grep LT_ || echo "No LT_ environment variables set"
echo ""

# Default PORT if not provided by the environment
: "${PORT:=5000}"
echo "Port: ${PORT}"
echo ""

# Verify Flask is available before starting
echo "Verifying Flask installation..."
/app/venv/bin/python -c "import flask; print('✓ Flask version:', flask.__version__)"

# Verify LibreTranslate can be imported
echo "Verifying LibreTranslate installation..."
/app/venv/bin/python -c "import libretranslate; print('✓ LibreTranslate imported successfully')"
echo ""

# VERIFY ARGOS MODELS (Fail-fast if models missing)
echo "Verifying Argos models are installed..."
/app/venv/bin/python -c "
from argostranslate import translate
import sys

try:
    langs = translate.get_installed_languages()
    codes = {lang.code for lang in langs}
    
    if len(langs) == 0:
        print('✗ FATAL: No Argos models installed!')
        sys.exit(1)
    
    print(f'✓ Found {len(langs)} languages: {sorted(codes)}')
    
    # Verify required languages
    required = {'en', 'hi'}
    missing = required - codes
    if missing:
        print(f'✗ WARNING: Missing required languages: {missing}')
    else:
        print('✓ Required languages (en, hi) verified')
        
except Exception as e:
    print(f'✗ ERROR: Model verification failed: {e}')
    sys.exit(1)
"

if [ $? -ne 0 ]; then
    echo "✗ Model verification failed! Cannot start application."
    exit 1
fi

echo ""
echo "=========================================="
echo "✓ All pre-flight checks passed!"
echo "=========================================="
echo "Starting LibreTranslate..."
echo "  Host: 0.0.0.0"
echo "  Port: ${PORT:-5000}"
echo "  Languages: en,hi,mr"
echo "  Threads: 4"
echo "=========================================="
echo ""

exec /app/venv/bin/python main.py --host 0.0.0.0 --port "${PORT:-5000}" --load-only en,hi,mr --threads 4