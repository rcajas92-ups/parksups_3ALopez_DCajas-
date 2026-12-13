FROM python:3.12-slim

RUN useradd -m appuser
WORKDIR /app
ENV PYTHONPATH=/app

COPY comun/ ./comun/
COPY panel/ ./panel/

USER appuser

CMD ["python", "-u", "panel/panel.py"]