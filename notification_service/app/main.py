import uvicorn
import logging
from fastapi import FastAPI
from contextlib import asynccontextmanager

from notification_service.app.config import Config
from notification_service.app.rabbitmq_listener import start_listener_thread, stop_listener
from notification_service.app.consul_client import register_service, deregister_service
from notification_service.app.utils import success_messages
from notification_service.app.utils.constants import HttpStatus
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] [%(name)s] %(message)s"
)
logger = logging.getLogger("notification_service")

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Start Consul self-registration
    await register_service()
    # Start the background daemon RabbitMQ listener thread
    start_listener_thread()
    yield
    # Shutdown listener and Consul deregister
    stop_listener()
    await deregister_service()

app = FastAPI(
    title="Leave Management System - Notification Service",
    version="1.0.0",
    lifespan=lifespan
)

@app.get("/health", tags=["Health"])
async def health():
    return {
        "status": "success",
        "httpStatus": HttpStatus.OK,
        "message": success_messages.HEALTH_CHECK_OK,
        "data": {}
    }

if __name__ == "__main__":
    uvicorn.run("main:app", host="0.0.0.0", port=Config.SERVICE_PORT, reload=True)
