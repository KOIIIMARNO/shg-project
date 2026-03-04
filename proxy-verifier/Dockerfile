FROM python:3.11-slim

WORKDIR /app

COPY proxy-verifier/requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY proxy-verifier/ ./
COPY certs/ ./certs/

EXPOSE 8000

# Запускаем через CLI — это работает всегда
CMD ["uvicorn", "app:app", "--host", "0.0.0.0", "--port", "8000", "--ssl-certfile", "certs/server.crt", "--ssl-keyfile", "certs/server.key", "--ssl-ca-certs", "certs/ca.crt"]