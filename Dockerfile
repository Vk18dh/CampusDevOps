# 1. Base image: slim Debian + Python 3.13 (much smaller than full python:3.13)
FROM python:3.13-slim

# 2. Container runtime best-practice environment variables
#    PYTHONDONTWRITEBYTECODE=1 -> skip creating .pyc files inside container
#    PYTHONUNBUFFERED=1        -> print logs immediately (great for `docker logs`)
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

# 3. Working directory inside the container filesystem
WORKDIR /app

# 4. LAYER CACHING TRICK:
#    Copy ONLY requirements.txt first and install dependencies.
#    If you edit app code later, Docker reuses this cached layer instead of re-downloading packages!
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# 5. Copy the application source code and static frontend
COPY backend ./backend
COPY frontend ./frontend

# 6. SECURITY: create a non-root user so the app never runs as root inside the container
RUN adduser --disabled-password --gecos "" appuser \
    && chown -R appuser:appuser /app
USER appuser

# 7. Document the port our FastAPI app listens on
EXPOSE 8000

# 8. Bind to 0.0.0.0 (NOT 127.0.0.1!) so Docker port forwarding (-p 8000:8000) can reach it.
CMD ["uvicorn", "backend.main:app", "--host", "0.0.0.0", "--port", "8000"]
