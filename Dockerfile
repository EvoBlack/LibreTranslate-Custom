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

# Install dependencies and compile translations
RUN ./venv/bin/pip install --no-cache-dir --upgrade pip \
    && ./venv/bin/pip install --no-cache-dir Babel==2.12.1 \
    && ./venv/bin/python scripts/compile_locales.py \
    && if [ "$INSTALL_TORCH" = "true" ]; then ./venv/bin/pip install --no-cache-dir torch==2.2.0 --extra-index-url https://download.pytorch.org/whl/cpu; fi \
    && ./venv/bin/pip install --no-cache-dir "numpy<2" \
    && ./venv/bin/pip install --no-cache-dir -e . \
    && ./venv/bin/python -c "import flask; print('Flask version:', flask.__version__)" \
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
RUN /app/venv/bin/python -c "import flask; print('Flask version:', flask.__version__)"

# Skip model installation - use local models from models/ directory

# Expose port
EXPOSE ${PORT}

# Use the entrypoint script which expands $PORT reliably and is executable
ENTRYPOINT ["/app/entrypoint.sh"]
