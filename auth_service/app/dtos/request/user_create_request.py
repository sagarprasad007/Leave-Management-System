from typing import Optional
from auth_service.app.dtos.request.login_request import CamelModel

class UserCreateRequest(CamelModel):
    email: str
    password: str
    role: str
    manager_id: Optional[str] = None
