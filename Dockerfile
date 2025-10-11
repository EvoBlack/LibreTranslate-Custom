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
    && python -c "import flask; print('✓ Flask version:', flask.__version__)" \
    && python -c "import libretranslate; print('✓ LibreTranslate imported successfully')"

# Install Argos models for English-Hindi translation
RUN echo "Installing Argos models for English-Hindi..." \
    && python scripts/install_models.py --load_only_lang_codes en,hi \
    && echo "Verifying installed models..." \
    && python -c "from argostranslate import translate; langs = [str(lang) for lang in translate.get_installed_languages()]; print('✓ Installed languages:', langs); assert len(langs) >= 2, 'Not enough languages installed'" \
    && echo "✓ Model installation verified"

# VERIFY models can be loaded and used (fail-fast during build)
RUN echo "Testing model loading and translation..." \
    && python -c "\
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

# Health check with extended grace period for model loading
HEALTHCHECK --interval=30s --timeout=15s --start-period=90s --retries=3 \
    CMD python scripts/healthcheck.py || exit 1

# Start the application (no delay needed - models pre-loaded in main.py)
CMD ["python", "main.py", "--host", "0.0.0.0", "--port", "5000", "--load-only", "en,hi", "--threads", "4"]