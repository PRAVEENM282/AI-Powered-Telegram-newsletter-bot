FROM python:3.10-slim

WORKDIR /app

COPY requirements.txt .

RUN pip install --no-cache-dir -r requirements.txt

COPY . .

# Ensure data directory exists
RUN mkdir -p /app/data

# Run uvicorn server (which will host the API and Telegram bot)
CMD uvicorn app.main:app --host 0.0.0.0 --port ${API_PORT:-8000}
