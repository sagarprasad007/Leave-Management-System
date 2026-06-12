import pika
import json
import logging
import threading
import time
from notification_service.app.config import Config
from notification_service.app.utils import logger_messages, error_messages
from notification_service.app.utils.helper import validate_notification_payload

logger = logging.getLogger("notification_service")

class RabbitMQListener:
    def __init__(self):
        self.connection = None
        self.channel = None
        self.should_run = True

    def connect(self):
        credentials = pika.PlainCredentials(Config.RABBITMQ_USER, Config.RABBITMQ_PASSWORD)
        parameters = pika.ConnectionParameters(
            host=Config.RABBITMQ_HOST,
            port=Config.RABBITMQ_PORT,
            credentials=credentials,
            connection_attempts=10,  # Try connecting multiple times during startup
            retry_delay=5
        )
        
        while self.should_run:
            try:
                self.connection = pika.BlockingConnection(parameters)
                self.channel = self.connection.channel()
                
                # Declare the exchange (ensure it is declared)
                self.channel.exchange_declare(
                    exchange=Config.RABBITMQ_EXCHANGE,
                    exchange_type='fanout',
                    durable=True
                )
                
                # Declare the queue
                self.channel.queue_declare(
                    queue=Config.RABBITMQ_QUEUE,
                    durable=True
                )
                
                # Bind the queue to exchange
                self.channel.queue_bind(
                    queue=Config.RABBITMQ_QUEUE,
                    exchange=Config.RABBITMQ_EXCHANGE,
                    routing_key=''
                )
                
                logger.info(logger_messages.LISTENING.format(queue=Config.RABBITMQ_QUEUE))
                
                self.channel.basic_consume(
                    queue=Config.RABBITMQ_QUEUE,
                    on_message_callback=self.on_message_callback,
                    auto_ack=False
                )
                
                # Block and consume messages
                self.channel.start_consuming()
            except pika.exceptions.AMQPConnectionError:
                logger.warning("RabbitMQ connection lost. Retrying in 5 seconds...")
                time.sleep(5)
            except Exception as e:
                logger.error(logger_messages.ERROR_LOG.format(error_details=f"Listener main loop error: {str(e)}"))
                time.sleep(5)

    def on_message_callback(self, ch, method, properties, body):
        try:
            payload = json.loads(body.decode('utf-8'))
            if not validate_notification_payload(payload):
                logger.error(error_messages.MESSAGE_PROCESSING_ERROR.format(details="Invalid payload structure"))
                ch.basic_ack(delivery_tag=method.delivery_tag)
                return
            
            event_type = payload["event"]
            data = payload["data"]
            
            logger.info(logger_messages.RECEIVED_EVENT.format(event_type=event_type))
            
            if event_type == "leave.applied":
                logger.info(logger_messages.NOTIFICATION_APPLIED.format(
                    user_id=data.get("userId"),
                    leave_type=data.get("leaveType"),
                    days=data.get("numberOfDays"),
                    start_date=data.get("startDate"),
                    end_date=data.get("endDate"),
                    reason=data.get("reason"),
                    status=data.get("status"),
                    manager_id=data.get("reportingManager")
                ))
            elif event_type == "leave.approved":
                logger.info(logger_messages.NOTIFICATION_APPROVED.format(
                    leave_id=data.get("leaveId"),
                    user_id=data.get("userId"),
                    manager_id=data.get("reportingManager")
                ))
            elif event_type == "leave.rejected":
                logger.info(logger_messages.NOTIFICATION_REJECTED.format(
                    leave_id=data.get("leaveId"),
                    user_id=data.get("userId"),
                    manager_id=data.get("reportingManager"),
                    comments=data.get("comments") or "No comments provided"
                ))
            else:
                logger.warning(f"Unknown leave event type received: {event_type}")
                
            # Acknowledge the message
            ch.basic_ack(delivery_tag=method.delivery_tag)
            
        except Exception as e:
            logger.error(error_messages.MESSAGE_PROCESSING_ERROR.format(details=str(e)))
            # Requeue if parsing failed or log error and ack to prevent loop lock
            ch.basic_ack(delivery_tag=method.delivery_tag)

    def stop(self):
        self.should_run = False
        if self.channel:
            try:
                self.channel.stop_consuming()
            except Exception:
                pass
        if self.connection:
            try:
                self.connection.close()
            except Exception:
                pass

_listener = RabbitMQListener()

def start_listener_thread():
    t = threading.Thread(target=_listener.connect, daemon=True)
    t.start()

def stop_listener():
    _listener.stop()
