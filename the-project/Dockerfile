FROM python:3.11-slim

WORKDIR /the-project

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY the-project.py .
CMD ["python", "the-project.py"]
