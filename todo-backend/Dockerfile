FROM python:3.11-slim

WORKDIR /todo-backend

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY todo-backend.py .
CMD ["python", "todo-backend.py"]
