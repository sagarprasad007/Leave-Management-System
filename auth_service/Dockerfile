FROM python:3.10-slim

WORKDIR /app

COPY requirements.txt .

RUN pip install --no-cache-dir -r requirements.txt

COPY . /app/auth_service

EXPOSE 8001

ENV PYTHONPATH=/app

CMD ["python", "auth_service/app/main.py"]
