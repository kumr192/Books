FROM python:3.12-slim

ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    PIP_NO_CACHE_DIR=1

# System deps: ffmpeg for audio normalization, libmagic for MIME sniffing,
# pango/cairo/gdk-pixbuf for WeasyPrint PDF rendering.
RUN apt-get update && apt-get install -y --no-install-recommends \
        ffmpeg \
        libmagic1 \
        libpango-1.0-0 \
        libpangoft2-1.0-0 \
        libcairo2 \
        libgdk-pixbuf-2.0-0 \
        fonts-dejavu-core \
        ca-certificates \
        curl \
    && rm -rf /var/lib/apt/lists/*

RUN pip install --no-cache-dir uv

WORKDIR /app

COPY pyproject.toml ./
RUN uv pip install --system --no-cache .

COPY app ./app
COPY scripts ./scripts

ENV DATA_DIR=/data
RUN mkdir -p /data

EXPOSE 8000

# Start command is supplied per Railway service:
#   web:    uvicorn app.main:app --host 0.0.0.0 --port $PORT
#   worker: rq worker -u $REDIS_URL clearcast
