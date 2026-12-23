# 1. Base Image
FROM python:3.11-slim

# 2. Environment variables
ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    PYTHONPATH=/app/src \
    PORT=8000

# 3. Working directory
WORKDIR /app

# 4. Install uv binary (pinned for reproducible builds)
COPY --from=ghcr.io/astral-sh/uv:0.12.0 /uv /uvx /bin/

# 5. Copy dependency files first (Docker layer cache)
COPY pyproject.toml uv.lock ./

# 6. Install production dependencies into /app/.venv
RUN uv sync --frozen --no-dev --no-install-project

# 7. Copy application source code
COPY src/ ./src/

# 8. Create non-root user and writable data directory for chat_history.json
RUN groupadd --system appuser \
    && useradd --system --gid appuser --no-create-home appuser \
    && mkdir -p /app/src/web_chatbot/data \
    && chown -R appuser:appuser /app/src/web_chatbot/data

USER appuser

# 9. Expose port
EXPOSE 8000

# 10. Health check (uses stdlib urllib so we don't need to install curl)
HEALTHCHECK --interval=30s --timeout=5s --start-period=10s --retries=3 \
    CMD /app/.venv/bin/python -c "import os, urllib.request; urllib.request.urlopen(f'http://127.0.0.1:{os.getenv(\"PORT\", \"8000\")}/health')"

# 11. Start FastAPI directly from the venv (fast, no uv cache writes as non-root)
CMD ["sh", "-c", "/app/.venv/bin/uvicorn web_chatbot.main:app --host 0.0.0.0 --port ${PORT:-8000}"]