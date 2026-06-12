from auth_service.app.domain.repositories.user_repository import UserRepository
from auth_service.app.domain.interfaces.i_user_repository import IUserRepository
from auth_service.app.services.auth_service import AuthService
from auth_service.app.services.interfaces.i_auth_service import IAuthService

# Define singletons for in-memory life cycle
_user_repository: IUserRepository = UserRepository()
_auth_service: IAuthService = AuthService(_user_repository)

def get_user_repository() -> IUserRepository:
    return _user_repository

def get_auth_service() -> IAuthService:
    return _auth_service
