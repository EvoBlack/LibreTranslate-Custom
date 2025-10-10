# ------------------------------
# Stage 1: Builder
# ------------------------------
FROM python:3.11.11-slim-bullseye AS builder

WORKDIR /app

# Avoid interactive prompts during apt installs
ARG DEBIAN_FRONTEND=noninteractive

# Build-time arg to avoid installing heavy packages like torch during CI/platform builds
ARG INSTALL_TORCH=false

# Install build dependencies
RUN apt-get update -qq \
    && apt-get install -y --no-install-recommends pkg-config gcc g++ \
    && apt-get upgrade -y \
    && apt-get clean \
    && rm -rf /var/lib/apt/lists/*

# Create virtual environment
RUN python -m venv venv && ./venv/bin/pip install --no-cache-dir --upgrade pip

# Copy project files
COPY . .

# Copy entrypoint.sh explicitly to the correct location
COPY docker/entrypoint.sh /app/docker/entrypoint.sh

# Make entrypoint executable in the builder image so the exec bit is preserved when copying
RUN chmod +x /app/docker/entrypoint.sh

# Install dependencies step by step with explicit Flask installation
RUN ./venv/bin/pip install --no-cache-dir --upgrade pip \
    && ./venv/bin/pip install --no-cache-dir Babel==2.12.1 \
    && ./venv/bin/python scripts/compile_locales.py \
    && ./venv/bin/pip install --no-cache-dir "numpy<2" \
    && ./venv/bin/pip install --no-cache-dir Flask==2.2.5 \
    && ./venv/bin/pip install --no-cache-dir flask-swagger==0.2.14 \
    && ./venv/bin/pip install --no-cache-dir flask-swagger-ui==4.11.1 \
    && ./venv/bin/pip install --no-cache-dir Flask-Limiter==2.6.3 \
    && ./venv/bin/pip install --no-cache-dir Flask-Babel==3.1.0 \
    && ./venv/bin/pip install --no-cache-dir Flask-Session==0.4.0 \
    && ./venv/bin/pip install --no-cache-dir waitress==2.1.2 \
    && ./venv/bin/pip install --no-cache-dir expiringdict==1.2.2 \
    && ./venv/bin/pip install --no-cache-dir langdetect==1.0.9 \
    && ./venv/bin/pip install --no-cache-dir lexilang==1.0.6 \
    && ./venv/bin/pip install --no-cache-dir morfessor==2.0.6 \
    && ./venv/bin/pip install --no-cache-dir appdirs==1.4.4 \
    && ./venv/bin/pip install --no-cache-dir APScheduler==3.9.1 \
    && ./venv/bin/pip install --no-cache-dir translatehtml==1.5.2 \
    && ./venv/bin/pip install --no-cache-dir argos-translate-files==1.4.0 \
    && ./venv/bin/pip install --no-cache-dir itsdangerous==2.1.2 \
    && ./venv/bin/pip install --no-cache-dir Werkzeug==2.3.8 \
    && ./venv/bin/pip install --no-cache-dir requests==2.31.0 \
    && ./venv/bin/pip install --no-cache-dir redis==4.4.4 \
    && ./venv/bin/pip install --no-cache-dir prometheus-client==0.15.0 \
    && ./venv/bin/pip install --no-cache-dir polib==1.1.1 \
    && ./venv/bin/pip install --no-cache-dir packaging==23.1 \
    && if [ "$INSTALL_TORCH" = "true" ]; then ./venv/bin/pip install --no-cache-dir torch==2.2.0 --extra-index-url https://download.pytorch.org/whl/cpu; fi \
    && ./venv/bin/pip install --no-cache-dir argostranslate==1.9.6 \
    && ./venv/bin/pip install --no-cache-dir -e . \
    && ./venv/bin/python -c "import flask; print('Flask version:', flask.__version__)" \
    && ./venv/bin/python -c "import libretranslate; print('LibreTranslate imported successfully')" \
    && ./venv/bin/pip cache purge

# ------------------------------
# Stage 2: Runtime
# ------------------------------
FROM python:3.11.11-slim-bullseye

# Default environment variables
ENV PORT=5000
ENV LT_SKIP_MODEL_INSTALL=false
ENV LT_LOAD_ONLY=en,hi,mr
ENV LT_INSTALL_MODELS=true

# Create non-root user
RUN addgroup --system --gid 1032 libretranslate \
    && adduser --system --uid 1032 libretranslate \
    && mkdir -p /home/libretranslate/.local \
    && chown -R libretranslate:libretranslate /home/libretranslate/.local

USER libretranslate
WORKDIR /app

# Copy built app from builder stage
COPY --from=builder --chown=1032:1032 /app /app
COPY --from=builder --chown=1032:1032 /app/venv/bin/ltmanage /usr/bin/

# Copy entrypoint from builder (keeps exec bit) into final image
COPY --from=builder --chown=1032:1032 /app/docker/entrypoint.sh /app/entrypoint.sh

# Verify Flask installation in runtime stage
RUN /app/venv/bin/python -c "import flask; print('Flask version:', flask.__version__)" \
    && /app/venv/bin/python -c "import libretranslate; print('LibreTranslate imported successfully')"

# Expose port
EXPOSE ${PORT}

# Use the entrypoint script which expands $PORT reliably and is executable
ENTRYPOINT ["/app/entrypoint.sh"]