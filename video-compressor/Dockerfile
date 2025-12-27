FROM python:3.11-slim

RUN apt-get update && apt-get install -y \
    ffmpeg \
    libv4l-dev \
    v4l-utils \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY app /app

EXPOSE 5000

ENV PYTHONUNBUFFERED=1

CMD ["python", "app.py"]