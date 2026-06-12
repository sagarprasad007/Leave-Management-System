import uvicorn
import logging
from fastapi import FastAPI
from api_gateway.app.config import Config
from api_gateway.app.router import router
from api_gateway.app.utils.logger_messages import STARTING_GATEWAY
from api_gateway.app.utils.constants import HttpStatus
# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] [%(name)s] %(message)s"
)
logger = logging.getLogger("gateway")

app = FastAPI(
    title="Leave Management System - API Gateway",
    version="1.0.0",
    docs_url="/docs"
)

# Root status endpoint for routing tests
@app.get("/health", tags=["Health"])
async def gateway_health():
    return {
        "status": "success",
        "httpStatus": HttpStatus.OK,
        "message": "Gateway is healthy and operational"
    }

# Include Gateway reverse proxy router
app.include_router(router)

if __name__ == "__main__":
    logger.info(STARTING_GATEWAY.format(port=Config.SERVICE_PORT))
    uvicorn.run("main:app", host="0.0.0.0", port=Config.SERVICE_PORT, reload=True)
