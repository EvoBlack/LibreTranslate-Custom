FROM python:3.11.11-slim-bullseye

WORKDIR /app

# Avoid interactive prompts during apt installs
ARG DEBIAN_FRONTEND=noninteractive

# Install system dependencies
RUN apt-get update -qq \
    && apt-get install -y --no-install-recommends pkg-config gcc g++ \
    && apt-get upgrade -y \
    && apt-get clean \
    && rm -rf /var/lib/apt/lists/*

# Copy requirements first for better caching
COPY requirements.txt .

# Install Python dependencies
RUN pip install --no-cache-dir --upgrade pip \
    && pip install --no-cache-dir -r requirements.txt

# Copy project files
COPY . .

# Compile translations and install the package
RUN python scripts/compile_locales.py \
    && pip install --no-cache-dir -e . \
    && python -c "import flask; print('Flask version:', flask.__version__)" \
    && python -c "import libretranslate; print('LibreTranslate imported successfully')" \
    && python scripts/install_models.py --load_only_lang_codes en,hi \
    && python -c "from argostranslate import translate; print('Installed languages:', [str(lang) for lang in translate.get_installed_languages()])"

# Create non-root user
RUN addgroup --system --gid 1032 libretranslate \
    && adduser --system --uid 1032 libretranslate \
    && mkdir -p /home/libretranslate/.local \
    && chown -R libretranslate:libretranslate /home/libretranslate/.local

# Set environment variables
ENV PORT=5000
ENV LT_SKIP_MODEL_INSTALL=true
ENV LT_LOAD_ONLY=en,hi
ENV LT_INSTALL_MODELS=false
ENV LT_UPDATE_MODELS=false

# Switch to non-root user
USER libretranslate

# Expose port
EXPOSE ${PORT}

# Create startup script with delay
RUN echo '#!/bin/bash\n\
echo "Starting LibreTranslate with 10-second delay..."\n\
sleep 10\n\
echo "Starting application..."\n\
python main.py --host 0.0.0.0 --port 5000 --load-only en,hi --threads 4\n\
' > /app/start.sh && chmod +x /app/start.sh

# Start the application with delay
CMD ["/app/start.sh"]