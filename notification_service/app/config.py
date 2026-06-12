import os

class Config:
    CONSUL_HOST: str = os.getenv("CONSUL_HOST", "consul")
    CONSUL_PORT: int = int(os.getenv("CONSUL_PORT", 8500))
    SERVICE_NAME: str = "notification-service"
    SERVICE_PORT: int = int(os.getenv("SERVICE_PORT", 8003))
    SERVICE_HOST: str = os.getenv("SERVICE_HOST", "notification_service")
    
    # RabbitMQ configs
    RABBITMQ_HOST: str = os.getenv("RABBITMQ_HOST", "rabbitmq")
    RABBITMQ_PORT: int = int(os.getenv("RABBITMQ_PORT", 5672))
    RABBITMQ_USER: str = os.getenv("RABBITMQ_USER", "guest")
    RABBITMQ_PASSWORD: str = os.getenv("RABBITMQ_PASSWORD", "guest")
    RABBITMQ_EXCHANGE: str = "leave_notifications"
    RABBITMQ_QUEUE: str = "notification_queue"
