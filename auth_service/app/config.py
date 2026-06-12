import os

class Config:
    CONSUL_HOST: str = os.getenv("CONSUL_HOST", "consul")
    CONSUL_PORT: int = int(os.getenv("CONSUL_PORT", 8500))
    JWT_SECRET: str = os.getenv("JWT_SECRET", "super_secret_jwt_key_2026")
    JWT_ALGORITHM: str = os.getenv("JWT_ALGORITHM", "HS256")
    SERVICE_NAME: str = "auth-service"
    SERVICE_PORT: int = int(os.getenv("SERVICE_PORT", 8001))
    # Expose host for register in consul
    SERVICE_HOST: str = os.getenv("SERVICE_HOST", "auth_service")
