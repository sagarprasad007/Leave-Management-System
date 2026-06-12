from abc import ABC, abstractmethod
from typing import Optional, List
from auth_service.app.dtos.request.login_request import LoginRequest
from auth_service.app.dtos.request.user_create_request import UserCreateRequest
from auth_service.app.dtos.response.login_response import LoginResponse
from auth_service.app.dtos.response.user_response import UserResponse

class IAuthService(ABC):
    @abstractmethod
    def authenticate(self, request: LoginRequest) -> Optional[LoginResponse]:
        pass

    @abstractmethod
    def register_user(self, request: UserCreateRequest) -> UserResponse:
        pass

    @abstractmethod
    def get_user_by_id(self, user_id: str) -> Optional[UserResponse]:
        pass

    @abstractmethod
    def get_all_users(self) -> List[UserResponse]:
        pass
