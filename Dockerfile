FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    AGROLAB_DB=/data/agrolab.db

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY app ./app

RUN useradd --create-home appuser \
    && mkdir -p /data /app/instance \
    && chown -R appuser /data /app
USER appuser

VOLUME /data
EXPOSE 8000

# SECRET_KEY обязателен: docker run -e SECRET_KEY=... (см. docs/ci-cd.md)
CMD ["gunicorn", "--bind", "0.0.0.0:8000", "--workers", "2", "app:create_app()"]
