import httpx
import logging
from api_gateway.app.config import Config
from api_gateway.app.utils.logger_messages import CONSUL_LOOKUP, CONSUL_RESOLVED

logger = logging.getLogger("gateway")

async def resolve_service(service_name: str) -> str:
    logger.info(CONSUL_LOOKUP.format(service_name=service_name))
    url = f"http://{Config.CONSUL_HOST}:{Config.CONSUL_PORT}/v1/catalog/service/{service_name}"
    try:
        async with httpx.AsyncClient(timeout=2.0) as client:
            response = await client.get(url)
            if response.status_code == 200:
                services = response.json()
                if services:
                    service_info = services[0]
                    # Direct check on ServiceAddress, fallback to Address
                    address = service_info.get("ServiceAddress") or service_info.get("Address")
                    port = service_info.get("ServicePort")
                    resolved_url = f"http://{address}:{port}"
                    logger.info(CONSUL_RESOLVED.format(service_name=service_name, address=address, port=port))
                    return resolved_url
    except Exception as e:
        logger.warning(f"Consul connection error during service discovery: {str(e)}")
        
    # Fallback addresses based on docker-compose networking
    if service_name == "auth-service":
        return "http://auth_service:8001"
    elif service_name == "leave-service":
        return "http://leave_service:8002"
        
    raise RuntimeError(f"Service {service_name} not found in Consul and no fallback defined.")
