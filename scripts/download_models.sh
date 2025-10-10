#!/bin/sh
set -e

# Example: Download all required model files if missing
# Replace the URLs below with your own public links (S3, Hugging Face, Google Drive, etc.)

MODEL_DIR="models/en-mr-onmt/data"
mkdir -p "$MODEL_DIR"

# Marathi model files (replace URLs with your own)
[ ! -f "$MODEL_DIR/all.en" ] && curl -L -o "$MODEL_DIR/all.en" "https://your-storage.com/path/all.en"
[ ! -f "$MODEL_DIR/all.mr" ] && curl -L -o "$MODEL_DIR/all.mr" "https://your-storage.com/path/all.mr"
[ ! -f "$MODEL_DIR/train.en" ] && curl -L -o "$MODEL_DIR/train.en" "https://your-storage.com/path/train.en"
[ ! -f "$MODEL_DIR/train.mr" ] && curl -L -o "$MODEL_DIR/train.mr" "https://your-storage.com/path/train.mr"
[ ! -f "$MODEL_DIR/valid.en" ] && curl -L -o "$MODEL_DIR/valid.en" "https://your-storage.com/path/valid.en"
[ ! -f "$MODEL_DIR/valid.mr" ] && curl -L -o "$MODEL_DIR/valid.mr" "https://your-storage.com/path/valid.mr"

# Samanantar files
[ ! -f "Samanantar.en-mr.en" ] && curl -L -o "Samanantar.en-mr.en" "https://your-storage.com/path/Samanantar.en-mr.en"
[ ! -f "Samanantar.en-mr.mr" ] && curl -L -o "Samanantar.en-mr.mr" "https://your-storage.com/path/Samanantar.en-mr.mr"
[ ! -f "Samanantar.en-mr.xml" ] && curl -L -o "Samanantar.en-mr.xml" "https://your-storage.com/path/Samanantar.en-mr.xml"

# Add more model files as needed

echo "Model download script complete."
