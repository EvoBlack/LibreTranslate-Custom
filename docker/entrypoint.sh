#!/bin/sh
set -e

echo "--- Environment Variables ---"
printenv
echo "--- Starting App ---"

# Default PORT if not provided by the environment
: "${PORT:=5000}"

# Verify Flask is available before starting
echo "Verifying Flask installation..."
/app/venv/bin/python -c "import flask; print('Flask version:', flask.__version__)"

# Verify LibreTranslate can be imported
echo "Verifying LibreTranslate installation..."
/app/venv/bin/python -c "import libretranslate; print('LibreTranslate imported successfully')"

# Download models at runtime if missing
echo "Checking for models..."
if [ -f "scripts/download_models.sh" ]; then
    sh scripts/download_models.sh
else
    echo "No download_models.sh script found, skipping model download"
fi

# Check if models need to be installed
echo "Checking for installed models..."
if [ "$LT_INSTALL_MODELS" = "true" ]; then
    echo "LT_INSTALL_MODELS is enabled - models will be installed at runtime"
else
    echo "LT_INSTALL_MODELS is disabled - using existing models"
fi

echo "Starting LibreTranslate with languages: en,hi,mr"
exec /app/venv/bin/python main.py --host 0.0.0.0 --port "${PORT:-5000}" --load-only en,hi,mr --threads 4