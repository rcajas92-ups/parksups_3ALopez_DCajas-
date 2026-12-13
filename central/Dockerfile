FROM python:3.12

RUN useradd -m appuser
WORKDIR /app
ENV PYTHONPATH=/app

RUN pip install --no-cache-dir psycopg[binary]

COPY comun/ ./comun/
COPY central/ ./central/

USER appuser

EXPOSE 5000/tcp
EXPOSE 5001/tcp
EXPOSE 6000/udp

CMD ["python", "-u", "central/central.py"]