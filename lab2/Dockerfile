FROM python:3.13.9-alpine3.22 AS builder

WORKDIR /build
COPY requirements.txt .
ARG PIP_INDEX_URL
RUN pip install --no-cache-dir --disable-pip-version-check --prefix=/install -r requirements.txt

FROM python:3.13.9-alpine3.22

WORKDIR /app
RUN mkdir -p /data
COPY --from=builder /install/ /usr/local/
COPY main.py .

EXPOSE 5000
CMD ["python", "main.py"]
