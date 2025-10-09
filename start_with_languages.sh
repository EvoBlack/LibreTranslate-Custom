#!/bin/bash
set -e

echo "Starting LibreTranslate with 3 global languages: English, Hindi, Marathi"

# Set environment variables for the 3 languages
export LT_LOAD_ONLY=en,hi,mr
export LT_UPDATE_MODELS=true
export LT_SKIP_MODEL_INSTALL=false

# Use pre-downloaded samantar model for Marathi (placed in ./samantar). Do not retrain.
echo "Installing/updating models for en,hi,mr (using existing samantar model if available)..."
python scripts/install_models.py --load_only_lang_codes en,hi,mr

# Start LibreTranslate with the specified languages
echo "Starting LibreTranslate server..."
exec python -m libretranslate --host 0.0.0.0 --port "${PORT:-5000}" --load-only en,hi,mr
