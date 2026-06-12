FROM python:3.10-slim

WORKDIR /app

COPY requirements.txt .

RUN pip install --no-cache-dir -r requirements.txt

COPY . /app/api_gateway

EXPOSE 8000

ENV PYTHONPATH=/app

CMD ["python", "api_gateway/app/main.py"]
