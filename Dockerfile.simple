FROM python:3.11-slim

WORKDIR /app

# Install system dependencies
RUN apt-get update && \
    apt-get install -y --no-install-recommends gcc g++ && \
    apt-get clean && \
    rm -rf /var/lib/apt/lists/*

# Install Python dependencies
RUN pip install --no-cache-dir flask flask-cors argostranslate

# Copy application
COPY simple_translate_app.py .
COPY scripts/install_models.py scripts/

# Install Argos translation models (English-Hindi)
RUN python scripts/install_models.py --load_only_lang_codes en,hi && \
    python -c "from argostranslate import translate; print('Models installed:', [str(l) for l in translate.get_installed_languages()])"

# Expose port
EXPOSE 5000

# Health check
HEALTHCHECK --interval=30s --timeout=10s --start-period=10s --retries=3 \
    CMD python -c "import requests; requests.get('http://localhost:5000/health').raise_for_status()"

# Run application
CMD ["python", "simple_translate_app.py"]

