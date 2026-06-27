FROM python:3.11-slim

# Tesseract is a system binary, not a pip package — needed for the OCR
# pipeline (see app/services/ocr/). Without this, evidence upload would
# silently produce empty extracted text on any deployed environment.
RUN apt-get update && apt-get install -y --no-install-recommends \
    tesseract-ocr \
    libpq-dev \
    gcc \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

# Render/Railway/Fly.io all set $PORT — default to 8000 for local docker run.
ENV PORT=8000
EXPOSE 8000

CMD uvicorn app.main:app --host 0.0.0.0 --port ${PORT}
