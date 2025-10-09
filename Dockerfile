FROM python:3.11.11-slim-bullseye AS builder

WORKDIR /app

# Build-time arg to avoid installing heavy packages (like torch) during CI/platform builds
ARG INSTALL_TORCH=false

ARG DEBIAN_FRONTEND=noninteractive
RUN apt-get update -qq \
  && apt-get -qqq install --no-install-recommends -y pkg-config gcc g++ \
  && apt-get upgrade --assume-yes \
  && apt-get clean \
  && rm -rf /var/lib/apt

RUN python -mvenv venv && ./venv/bin/pip install --no-cache-dir --upgrade pip

COPY . .

# Install package from source code, compile translations
RUN ./venv/bin/pip install Babel==2.12.1 && ./venv/bin/python scripts/compile_locales.py \
  && if [ "$INSTALL_TORCH" = "true" ]; then ./venv/bin/pip install torch==2.2.0 --extra-index-url https://download.pytorch.org/whl/cpu; fi \
  && ./venv/bin/pip install "numpy<2" \
  && ./venv/bin/pip install . \
  && ./venv/bin/pip cache purge

FROM python:3.11.11-slim-bullseye

# By default do NOT install models during image build on hosted platforms like Render
# (model installation can fail due to network, LFS or environment constraints). You
# can enable model install at build-time by passing --build-arg with_models=true.
ARG with_models=false
ARG models="en,hi,mr"
ENV LT_SKIP_MODEL_INSTALL=false
ENV LT_LOAD_ONLY=en,hi,mr

RUN addgroup --system --gid 1032 libretranslate && adduser --system --uid 1032 libretranslate && mkdir -p /home/libretranslate/.local && chown -R libretranslate:libretranslate /home/libretranslate/.local
USER libretranslate

COPY --from=builder --chown=1032:1032 /app /app
WORKDIR /app

COPY --from=builder --chown=1032:1032 /app/venv/bin/ltmanage /usr/bin/

EXPOSE 5000
# Start the server from this repository's code instead of the pip CLI.
# Use a login shell so the container expands $PORT at runtime and we run our local main.py.
ENTRYPOINT ["/bin/sh", "-c", "exec ./venv/bin/python main.py --host 0.0.0.0 --port \"${PORT:-5000}\" --load-only en,hi,mr --threads 4"]

