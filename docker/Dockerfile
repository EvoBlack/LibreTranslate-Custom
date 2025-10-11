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
RUN ./venv/bin/pip install Babel==2.12.1 \
    && ./venv/bin/python scripts/compile_locales.py \
    && if [ "$INSTALL_TORCH" = "true" ]; then ./venv/bin/pip install torch==2.2.0 --extra-index-url https://download.pytorch.org/whl/cpu; fi \
    && ./venv/bin/pip install "numpy<2" \
    && ./venv/bin/pip install . \
    && ./venv/bin/pip cache purge

# Install Argos models during build (en, hi, mr)
RUN echo "Installing Argos models for English-Hindi-Marathi..." \
    && ./venv/bin/python scripts/install_models.py --load_only_lang_codes en,hi,mr \
    && echo "Verifying installed models..." \
    && ./venv/bin/python -c "from argostranslate import translate; langs = [str(lang) for lang in translate.get_installed_languages()]; print('✓ Installed languages:', langs); assert len(langs) >= 3, 'Not enough languages installed'" \
    && echo "✓ Model installation verified"

# VERIFY models can be loaded and used (fail-fast during build)
RUN echo "Testing model loading and translation..." \
    && ./venv/bin/python -c "\
from argostranslate import translate; \
import sys; \
print('Loading installed languages...'); \
langs = translate.get_installed_languages(); \
if len(langs) == 0: \
    print('✗ FATAL: No languages installed!'); \
    sys.exit(1); \
codes = {lang.code for lang in langs}; \
print(f'Found languages: {codes}'); \
if 'en' not in codes or 'hi' not in codes: \
    print(f'✗ FATAL: Missing en or hi. Found: {codes}'); \
    sys.exit(1); \
en = next(l for l in langs if l.code == 'en'); \
hi = next(l for l in langs if l.code == 'hi'); \
en_to_hi = en.get_translation(hi); \
if not en_to_hi: \
    print('✗ FATAL: No en→hi translation available'); \
    sys.exit(1); \
test_result = en_to_hi.translate('Hello'); \
print(f'✓ Translation test: Hello → {test_result}'); \
print('✓ All model verification passed!'); \
" && echo "✓ Models verified successfully during build"

# ------------------------------
# Stage 2: Runtime
# ------------------------------
FROM python:3.11.11-slim-bullseye

# Default environment variables
ENV PORT=5000
ENV LT_SKIP_MODEL_INSTALL=true
ENV LT_LOAD_ONLY=en,hi,mr
ENV LT_INSTALL_MODELS=false
ENV LT_UPDATE_MODELS=false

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

# Models are pre-installed during build stage, no runtime installation needed

# Expose port
EXPOSE ${PORT}

# Health check with extended grace period for model loading
HEALTHCHECK --interval=30s --timeout=15s --start-period=90s --retries=3 \
    CMD /app/venv/bin/python scripts/healthcheck.py || exit 1

# Use the entrypoint script which expands $PORT reliably and is executable
ENTRYPOINT ["/app/entrypoint.sh"]