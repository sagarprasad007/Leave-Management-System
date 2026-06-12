FROM python:3.10-slim

WORKDIR /app

COPY requirements.txt .

RUN pip install --no-cache-dir -r requirements.txt

COPY . /app/leave_service

EXPOSE 8002

ENV PYTHONPATH=/app

CMD ["python", "leave_service/app/main.py"]
