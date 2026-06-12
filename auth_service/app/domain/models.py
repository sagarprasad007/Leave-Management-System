from pydantic import BaseModel
from typing import Optional

class User(BaseModel):
    user_id: str
    email: str
    password: str
    role: str
    manager_id: Optional[str] = None
