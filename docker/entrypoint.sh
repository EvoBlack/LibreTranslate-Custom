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

# Download models at runtime if missing
sh scripts/download_models.sh

# Check if models need to be installed
echo "Checking for installed models..."
if [ "$LT_INSTALL_MODELS" = "true" ]; then
    echo "LT_INSTALL_MODELS is enabled - models will be installed at runtime"
else
    echo "LT_INSTALL_MODELS is disabled - using existing models"
fi

echo "Starting LibreTranslate with languages: en,hi,mr"
exec /app/venv/bin/python main.py --host 0.0.0.0 --port "${PORT:-5000}" --load-only en,hi,mr --threads 4
