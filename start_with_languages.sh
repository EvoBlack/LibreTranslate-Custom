#!/bin/bash
set -e

echo "Starting LibreTranslate with 5 global languages: English, Hindi, Spanish, French, German"

# Set environment variables for the 5 languages
export LT_LOAD_ONLY=en,hi,es,fr,de
export LT_UPDATE_MODELS=true
export LT_SKIP_MODEL_INSTALL=false

# Install/update models if needed
echo "Installing/updating language models..."
python scripts/install_models.py --load_only_lang_codes en,hi,es,fr,de

# Start LibreTranslate with the specified languages
echo "Starting LibreTranslate server..."
exec python -m libretranslate --host 0.0.0.0 --port "${PORT:-5000}" --load-only en,hi,es,fr,de
