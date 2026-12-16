FROM python:3.12-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY main.py .

# Run as non-root (local-disk uploads go to /tmp/uploads, world-writable on slim)
RUN useradd --create-home --uid 10001 appuser && mkdir -p /tmp/uploads && chown -R appuser:appuser /app /tmp/uploads
USER appuser

EXPOSE 8000

HEALTHCHECK --interval=10s --timeout=5s --retries=3 \
  CMD python -c "import urllib.request; urllib.request.urlopen('http://localhost:8000/health')"

CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]
