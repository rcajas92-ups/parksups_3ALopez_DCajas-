FROM python:3.12-slim

RUN useradd -m appuser
WORKDIR /app
ENV PYTHONPATH=/app

COPY comun/ ./comun/
COPY administrador/ ./administrador/

USER appuser

ENTRYPOINT ["python", "-u", "administrador/administrador.py"]