FROM python:3.11-slim

WORKDIR /ping-pong

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY ping-pong.py .
CMD ["python", "ping-pong.py"]
