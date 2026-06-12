import os

class Config:
    CONSUL_HOST: str = os.getenv("CONSUL_HOST", "consul")
    CONSUL_PORT: int = int(os.getenv("CONSUL_PORT", 8500))
    JWT_SECRET: str = os.getenv("JWT_SECRET", "super_secret_jwt_key_2026")
    JWT_ALGORITHM: str = os.getenv("JWT_ALGORITHM", "HS256")
    SERVICE_NAME: str = "api-gateway"
    SERVICE_PORT: int = int(os.getenv("SERVICE_PORT", 8000))
    
    # Circuit Breaker configs
    FAILURE_THRESHOLD: int = int(os.getenv("CB_FAILURE_THRESHOLD", 3))
    RECOVERY_TIMEOUT: float = float(os.getenv("CB_RECOVERY_TIMEOUT", 10.0))  # seconds
