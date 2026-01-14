FROM python:3.11-slim

WORKDIR /app

# Install system dependencies including ffmpeg and git
RUN apt-get update && apt-get install -y \
    gcc \
    g++ \
    ffmpeg \
    postgresql-client \
    git \
    && rm -rf /var/lib/apt/lists/*

# Copy requirements first for better caching
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application code
COPY . .

# Create models directory
RUN mkdir -p /models

# Run the worker
CMD ["celery", "-A", "worker.celery_app", "worker", "--loglevel=info"]
