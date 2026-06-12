from typing import Optional
from auth_service.app.dtos.request.login_request import CamelModel

class UserResponse(CamelModel):
    user_id: str
    email: str
    role: str
    manager_id: Optional[str] = None
