import jwt
import time
from auth_service.app.config import Config

def create_jwt(user_id: str, role: str) -> str:
    payload = {
        "userId": user_id,
        "role": role,
        "exp": time.time() + 3600  # Token expires in 1 hour
    }
    return jwt.encode(payload, Config.JWT_SECRET, algorithm=Config.JWT_ALGORITHM)
