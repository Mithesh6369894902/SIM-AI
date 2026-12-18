FROM python:3.11-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1 \
    APP_ENV=production \
    SIM_RUNTIME_MODE=cloud \
    OLLAMA_ENABLED=false \
    SHIELD_LOCAL_ONLY=true \
    SHIELD_CLOUD_ENABLED=false

WORKDIR /app

COPY requirements-cloud.txt ./requirements-cloud.txt
RUN pip install --upgrade pip && pip install -r requirements-cloud.txt

COPY app ./app

RUN useradd --create-home --shell /bin/bash simuser && chown -R simuser:simuser /app
USER simuser

EXPOSE 8000

CMD ["sh", "-c", "uvicorn app.main:app --host 0.0.0.0 --port ${PORT:-8000} --proxy-headers --forwarded-allow-ips='*'"]
