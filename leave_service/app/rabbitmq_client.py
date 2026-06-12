import pika
import json
import logging
from leave_service.app.config import Config
from leave_service.app.utils import logger_messages

logger = logging.getLogger("leave_service")

def publish_leave_event(event_type: str, data: dict) -> None:
    """
    Publishes a leave event payload to RabbitMQ.
    """
    try:
        credentials = pika.PlainCredentials(Config.RABBITMQ_USER, Config.RABBITMQ_PASSWORD)
        parameters = pika.ConnectionParameters(
            host=Config.RABBITMQ_HOST,
            port=Config.RABBITMQ_PORT,
            credentials=credentials,
            connection_attempts=3,
            retry_delay=2
        )
        
        # Connect to RabbitMQ broker
        connection = pika.BlockingConnection(parameters)
        channel = connection.channel()
        
        # Declare direct/fanout exchange
        channel.exchange_declare(exchange=Config.RABBITMQ_EXCHANGE, exchange_type='fanout', durable=True)
        
        # Prepare message payload
        payload = {
            "event": event_type,
            "data": data
        }
        
        message_body = json.dumps(payload)
        
        # Publish message
        channel.basic_publish(
            exchange=Config.RABBITMQ_EXCHANGE,
            routing_key='',
            body=message_body,
            properties=pika.BasicProperties(
                delivery_mode=2,  # Make message persistent
                content_type='application/json'
            )
        )
        
        connection.close()
        logger.info(logger_messages.RABBITMQ_PUBLISH.format(leave_id=data.get("leaveId", "N/A"), status=data.get("status", "N/A")))
        
    except Exception as e:
        logger.error(logger_messages.RABBITMQ_FAIL.format(error_details=str(e)))
