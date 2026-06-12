FROM python:3.10-slim

WORKDIR /app

COPY requirements.txt .

RUN pip install --no-cache-dir -r requirements.txt

COPY . /app/notification_service

EXPOSE 8003

ENV PYTHONPATH=/app

CMD ["python", "notification_service/app/main.py"]
