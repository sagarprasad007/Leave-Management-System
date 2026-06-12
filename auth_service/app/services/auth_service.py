import uuid
import httpx
import logging
from typing import Optional, List
from auth_service.app.services.interfaces.i_auth_service import IAuthService
from auth_service.app.domain.interfaces.i_user_repository import IUserRepository
from auth_service.app.domain.models import User
from auth_service.app.dtos.request.login_request import LoginRequest
from auth_service.app.dtos.request.user_create_request import UserCreateRequest
from auth_service.app.dtos.response.login_response import LoginResponse
from auth_service.app.dtos.response.user_response import UserResponse
from auth_service.app.auth_handler import create_jwt
from auth_service.app.utils.helper import validate_email, validate_password, validate_role
from auth_service.app.utils import error_messages, logger_messages
from auth_service.app.config import Config

logger = logging.getLogger("auth_service")

class AuthService(IAuthService):
    def __init__(self, user_repository: IUserRepository):
        self.user_repo = user_repository

    async def authenticate(self, request: LoginRequest) -> Optional[LoginResponse]:
        logger.info(logger_messages.LOGIN_ATTEMPT.format(email=request.email))
        
        # Validations via helper logic
        validate_email(request.email)
        validate_password(request.password)
        
        user = self.user_repo.get_by_email(request.email)
        if not user or user.password != request.password:
            raise ValueError(error_messages.INVALID_CREDENTIALS)
            
        logger.info(logger_messages.LOGIN_SUCCESSFUL.format(user_id=user.user_id))
        token = create_jwt(user.user_id, user.role)
        return LoginResponse(access_token=token)

    async def register_user(self, request: UserCreateRequest) -> UserResponse:
        validate_email(request.email)
        validate_password(request.password)
        validate_role(request.role)
        
        existing = self.user_repo.get_by_email(request.email)
        if existing:
            raise ValueError(error_messages.USER_ALREADY_EXISTS.format(email=request.email))
            
        # Generate new employee id
        user_id = f"emp{str(uuid.uuid4())[:6]}"
        
        new_user = User(
            user_id=user_id,
            email=request.email,
            password=request.password,
            role=request.role,
            manager_id=request.manager_id
        )
        
        self.user_repo.add(new_user)
        logger.info(logger_messages.USER_CREATED.format(user_id=user_id, role=request.role))
        
        # Trigger leave initialization in Leave Service asynchronously
        try:
            logger.info(logger_messages.LEAVE_INIT_TRIGGER.format(user_id=user_id))
            async with httpx.AsyncClient(timeout=3.0) as client:
                # Query consul for leave-service dynamic address
                consul_url = f"http://{Config.CONSUL_HOST}:{Config.CONSUL_PORT}/v1/catalog/service/leave-service"
                leave_url = "http://leave_service:8002"  # standard docker network fallback
                try:
                    resp = await client.get(consul_url)
                    if resp.status_code == 200:
                        services = resp.json()
                        if services:
                            addr = services[0].get("ServiceAddress") or services[0].get("Address")
                            port = services[0].get("ServicePort")
                            leave_url = f"http://{addr}:{port}"
                except Exception as consul_err:
                    logger.warning(f"Consul resolution failed: {str(consul_err)}. Using fallback Leave service URL.")
                
                # Make POST call to initialize balances in leave service
                init_resp = await client.post(
                    f"{leave_url}/api/v1/leaves/balances/initialize",
                    json={"userId": user_id}
                )
                if init_resp.status_code not in (200, 201):
                    logger.error(error_messages.LEAVE_INIT_FAILED.format(user_id=user_id))
        except Exception as e:
            logger.error(f"Failed calling leave service initialization: {str(e)}")
            
        return UserResponse(
            user_id=new_user.user_id,
            email=new_user.email,
            role=new_user.role,
            manager_id=new_user.manager_id
        )

    async def get_user_by_id(self, user_id: str) -> Optional[UserResponse]:
        user = self.user_repo.get_by_id(user_id)
        if not user:
            raise ValueError(error_messages.USER_NOT_FOUND.format(user_id=user_id))
        return UserResponse(
            user_id=user.user_id,
            email=user.email,
            role=user.role,
            manager_id=user.manager_id
        )

    async def get_all_users(self) -> List[UserResponse]:
        users = self.user_repo.get_all()
        return [
            UserResponse(
                user_id=u.user_id,
                email=u.email,
                role=u.role,
                manager_id=u.manager_id
            )
            for u in users
        ]
