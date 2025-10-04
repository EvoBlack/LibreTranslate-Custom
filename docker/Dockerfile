# ------------------------------
# Stage 1: Builder
# ------------------------------
FROM python:3.11.11-slim-bullseye AS builder

WORKDIR /app

# Avoid interactive prompts during apt installs
ARG DEBIAN_FRONTEND=noninteractive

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

# Install dependencies and compile translations
RUN ./venv/bin/pip install Babel==2.12.1 \
    && ./venv/bin/python scripts/compile_locales.py \
    && ./venv/bin/pip install torch==2.2.0 --extra-index-url https://download.pytorch.org/whl/cpu \
    && ./venv/bin/pip install "numpy<2" \
    && ./venv/bin/pip install . \
    && ./venv/bin/pip cache purge

# ------------------------------
# Stage 2: Runtime
# ------------------------------
FROM python:3.11.11-slim-bullseye

# Default environment variable
ENV PORT=5000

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

# Optional: Install language models if requested
ARG with_models=false
ARG models=""
RUN if [ "$with_models" = "true" ]; then \
        if [ ! -z "$models" ]; then \
            ./venv/bin/python scripts/install_models.py --load_only_lang_codes "$models"; \
        else \
            ./venv/bin/python scripts/install_models.py; \
        fi \
    fi

# Expose port
EXPOSE ${PORT}

# Start the application using a shell to ensure $PORT expansion
ENTRYPOINT ["/bin/sh", "-c", "echo \"--- Environment Variables ---\" && printenv && echo \"--- Starting App ---\" && ./venv/bin/libretranslate --host 0.0.0.0 --port $PORT"]