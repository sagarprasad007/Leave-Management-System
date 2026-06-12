from typing import Optional, List, Dict
from auth_service.app.domain.interfaces.i_user_repository import IUserRepository
from auth_service.app.domain.models import User
from auth_service.app.utils.helper import validate_email, validate_password, validate_role

class UserRepository(IUserRepository):
    def __init__(self):
        # Seed predefined users
        self._users: Dict[str, User] = {
            "emp001": User(
                user_id="emp001",
                email="employee1@company.com",
                password="password123",
                role="Employee",
                manager_id="mgr001"
            ),
            "mgr001": User(
                user_id="mgr001",
                email="manager1@company.com",
                password="password123",
                role="Manager",
                manager_id=None
            )
        }

    def get_by_id(self, user_id: str) -> Optional[User]:
        return self._users.get(user_id)

    def get_by_email(self, email: str) -> Optional[User]:
        for user in self._users.values():
            if user.email.lower() == email.lower():
                return user
        return None

    def add(self, user: User) -> User:
        # Validate model fields via helper validators
        validate_email(user.email)
        validate_password(user.password)
        validate_role(user.role)
        self._users[user.user_id] = user
        return user

    def get_all(self) -> List[User]:
        return list(self._users.values())

