import httpx
import logging
from notification_service.app.config import Config
from notification_service.app.utils import logger_messages

logger = logging.getLogger("notification_service")

SERVICE_ID = f"{Config.SERVICE_NAME}-1"

async def register_service():
    url = f"http://{Config.CONSUL_HOST}:{Config.CONSUL_PORT}/v1/agent/service/register"
    registration_body = {
        "ID": SERVICE_ID,
        "Name": Config.SERVICE_NAME,
        "Address": Config.SERVICE_HOST,
        "Port": Config.SERVICE_PORT,
        "Check": {
            "HTTP": f"http://{Config.SERVICE_HOST}:{Config.SERVICE_PORT}/health",
            "Interval": "10s",
            "Timeout": "3s",
            "DeregisterCriticalServiceAfter": "1m"
        }
    }
    
    try:
        async with httpx.AsyncClient(timeout=3.0) as client:
            response = await client.put(url, json=registration_body)
            if response.status_code == 200:
                logger.info(logger_messages.SERVICE_REGISTERED.format(address=Config.SERVICE_HOST, port=Config.SERVICE_PORT))
            else:
                logger.error(f"Failed to register service with Consul: {response.text}")
    except Exception as e:
        logger.error(f"Consul connection error during self-registration: {str(e)}")

async def deregister_service():
    url = f"http://{Config.CONSUL_HOST}:{Config.CONSUL_PORT}/v1/agent/service/deregister/{SERVICE_ID}"
    try:
        async with httpx.AsyncClient(timeout=3.0) as client:
            response = await client.put(url)
            if response.status_code == 200:
                logger.info(logger_messages.SERVICE_DEREGISTERED)
            else:
                logger.error(f"Failed to deregister from Consul: {response.text}")
    except Exception as e:
        logger.error(f"Consul connection error during deregistration: {str(e)}")
