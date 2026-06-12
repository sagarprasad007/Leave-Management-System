from abc import ABC, abstractmethod
from typing import Optional, List
from auth_service.app.domain.models import User

class IUserRepository(ABC):
    @abstractmethod
    def get_by_id(self, user_id: str) -> Optional[User]:
        pass

    @abstractmethod
    def get_by_email(self, email: str) -> Optional[User]:
        pass

    @abstractmethod
    def add(self, user: User) -> User:
        pass

    @abstractmethod
    def get_all(self) -> List[User]:
        pass
