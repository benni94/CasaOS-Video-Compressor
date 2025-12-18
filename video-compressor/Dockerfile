FROM python:3.11-slim

RUN apt-get update && apt-get install -y ffmpeg && rm -rf /var/lib/apt/lists/*

WORKDIR /app
COPY app /app

RUN pip install flask

EXPOSE 5000
CMD ["python", "app.py"]