import uvicorn
import logging
from fastapi import FastAPI
from contextlib import asynccontextmanager

from leave_service.app.config import Config
from leave_service.app.controllers.leave_controller import router as leave_router
from leave_service.app.consul_client import register_service, deregister_service
from leave_service.app.utils import success_messages
from leave_service.app.utils.constants import HttpStatus
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] [%(name)s] %(message)s"
)
logger = logging.getLogger("leave_service")

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Register with Consul Service registry
    await register_service()
    yield
    # Deregister from Consul Service registry
    await deregister_service()

app = FastAPI(
    title="Leave Management System - Leave Service",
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

app.include_router(leave_router)

if __name__ == "__main__":
    uvicorn.run("main:app", host="0.0.0.0", port=Config.SERVICE_PORT, reload=True)
