FROM python:3.11-slim

WORKDIR /app

# Install system dependencies
RUN apt-get update && \
    apt-get install -y --no-install-recommends gcc g++ && \
    apt-get clean && \
    rm -rf /var/lib/apt/lists/*

# Copy requirements first for better caching
COPY requirements.txt .

# Install Python dependencies
RUN pip install --no-cache-dir --upgrade pip && \
    pip install --no-cache-dir -r requirements.txt

# Copy application files
COPY simple_translate_app.py .
COPY scripts/install_models.py scripts/

# Install Argos translation models
# Default: English-Hindi (customize via build args)
ARG INSTALL_LANGUAGES=en,hi
ENV INSTALL_LANGUAGES=${INSTALL_LANGUAGES}

RUN echo "Installing models for: ${INSTALL_LANGUAGES}" && \
    python scripts/install_models.py --load_only_lang_codes ${INSTALL_LANGUAGES} && \
    python -c "from argostranslate import translate; langs = [str(l) for l in translate.get_installed_languages()]; print('[OK] Models installed:', langs); assert len(langs) >= 2, 'Need at least 2 languages'" && \
    python scripts/verify_models.py ${INSTALL_LANGUAGES}

# Environment variables for production
ENV HOST=0.0.0.0
ENV PORT=5000
ENV DEBUG=false

# Expose port
EXPOSE ${PORT}

# Health check with generous timing for first startup
HEALTHCHECK --interval=30s --timeout=15s --start-period=45s --retries=3 \
    CMD python -c "import requests; requests.post('http://localhost:${PORT}/translate', json={'q':'test','source':'en','target':'hi'}, timeout=10).raise_for_status()"

# Run application with production server
CMD ["python", "simple_translate_app.py"]

