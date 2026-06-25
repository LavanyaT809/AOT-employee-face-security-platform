FROM python:3.10-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PYTHONUTF8=1

RUN apt-get update && apt-get install -y --no-install-recommends \
    libgl1 libglib2.0-0 libgomp1 \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app
COPY backend/requirements.txt /app/backend/requirements.txt
RUN --mount=type=cache,target=/root/.cache/pip \
    python -m pip install --upgrade pip \
    && python -m pip install --index-url https://download.pytorch.org/whl/cpu "torch==2.2.2+cpu" \
    && python -m pip install -r backend/requirements.txt

COPY alembic.ini /app/alembic.ini
COPY backend /app/backend

RUN useradd --create-home --uid 10001 aot \
    && mkdir -p /app/storage/events /app/known_faces /home/aot/.deepface/weights \
    && chown -R aot:aot /app/storage /app/known_faces /home/aot/.deepface
USER aot

EXPOSE 8000
HEALTHCHECK --interval=30s --timeout=5s --start-period=60s --retries=3 \
  CMD python -c "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8000/health', timeout=3)"

CMD ["sh", "-c", "python -m alembic upgrade head && python -m uvicorn backend.server:app --host 0.0.0.0 --port 8000 --workers 1"]
