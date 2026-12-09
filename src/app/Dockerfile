
FROM python:3.11-slim

COPY --from=ghcr.io/astral-sh/uv:latest /uv /uvx /bin/

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PORT=8080

WORKDIR /app

COPY pyproject.toml uv.lock* ./
RUN uv sync --no-dev --no-install-project

COPY main.py .

RUN useradd --create-home appuser
USER appuser

CMD exec uv run --no-sync gunicorn --bind :$PORT --workers 1 --threads 8 --timeout 0 main:app
