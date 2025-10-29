FROM python:3.11

WORKDIR /app

RUN apt-get update && apt-get install -y --no-install-recommends \
    ca-certificates \
    curl \
    gnupg \
    openssl 
    && update-ca-certificates \
    && rm -rf /var/lib/apt/lists/*
    
COPY ./images/backend/corp-certs/tma-ADCA-CA.crt /usr/local/share/ca-certificates/tma-ADCA-CA.crt
RUN update-ca-certificates

COPY ./src/backend/requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

ENV SSL_CERT_FILE=/etc/ssl/certs/ca-certificates.crt
ENV REQUESTS_CA_BUNDLE=/etc/ssl/certs/ca-certificates.crt

COPY ./src/backend/src ./src

EXPOSE 8000

CMD ["uvicorn", "src.main:app", "--host", "0.0.0.0", "--port", "8000", "--reload"]
