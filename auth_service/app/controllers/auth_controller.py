from fastapi import APIRouter, Depends
from fastapi.responses import JSONResponse
from fastapi.encoders import jsonable_encoder

from auth_service.app.dtos.request.login_request import LoginRequest
from auth_service.app.dtos.request.user_create_request import UserCreateRequest
from auth_service.app.services.interfaces.i_auth_service import IAuthService
from auth_service.app.di import get_auth_service
from auth_service.app.utils.constants import HttpStatus, ResponseStatus
from auth_service.app.utils import success_messages, error_messages

router = APIRouter(prefix="/api/v1/auth", tags=["Authentication"])

def make_response(status: ResponseStatus, http_status: HttpStatus, message: str, data: dict = None, status_code: int = 200) -> JSONResponse:
    return JSONResponse(
        status_code=status_code,
        content=jsonable_encoder({
            "status": status.value,
            "httpStatus": http_status.value,
            "message": message,
            "data": data or {}
        })
    )

@router.post("/login")
async def login(request: LoginRequest, auth_service: IAuthService = Depends(get_auth_service)):
    try:
        response_dto = await auth_service.authenticate(request)
        return make_response(
            status=ResponseStatus.SUCCESS,
            http_status=HttpStatus.OK,
            message=success_messages.LOGIN_SUCCESS,
            data=response_dto.model_dump(by_alias=True),
            status_code=200
        )
    except ValueError as e:
        return make_response(
            status=ResponseStatus.ERROR,
            http_status=HttpStatus.UNAUTHORIZED,
            message=str(e),
            status_code=401
        )
    except Exception as e:
        return make_response(
            status=ResponseStatus.ERROR,
            http_status=HttpStatus.INTERNAL_SERVER_ERROR,
            message=str(e),
            status_code=500
        )

@router.post("/register")
async def register(request: UserCreateRequest, auth_service: IAuthService = Depends(get_auth_service)):
    try:
        response_dto = await auth_service.register_user(request)
        return make_response(
            status=ResponseStatus.SUCCESS,
            http_status=HttpStatus.CREATED,
            message=success_messages.USER_REGISTERED,
            data=response_dto.model_dump(by_alias=True),
            status_code=201
        )
    except ValueError as e:
        return make_response(
            status=ResponseStatus.ERROR,
            http_status=HttpStatus.BAD_REQUEST,
            message=str(e),
            status_code=400
        )
    except Exception as e:
        return make_response(
            status=ResponseStatus.ERROR,
            http_status=HttpStatus.INTERNAL_SERVER_ERROR,
            message=str(e),
            status_code=500
        )

@router.get("/users/{user_id}")
async def get_user(user_id: str, auth_service: IAuthService = Depends(get_auth_service)):
    try:
        response_dto = await auth_service.get_user_by_id(user_id)
        return make_response(
            status=ResponseStatus.SUCCESS,
            http_status=HttpStatus.OK,
            message=success_messages.USER_FETCHED,
            data=response_dto.model_dump(by_alias=True),
            status_code=200
        )
    except ValueError as e:
        return make_response(
            status=ResponseStatus.ERROR,
            http_status=HttpStatus.NOT_FOUND,
            message=str(e),
            status_code=404
        )
    except Exception as e:
        return make_response(
            status=ResponseStatus.ERROR,
            http_status=HttpStatus.INTERNAL_SERVER_ERROR,
            message=str(e),
            status_code=500
        )

@router.get("/users")
async def get_all_users(auth_service: IAuthService = Depends(get_auth_service)):
    try:
        users = await auth_service.get_all_users()
        return make_response(
            status=ResponseStatus.SUCCESS,
            http_status=HttpStatus.OK,
            message=success_messages.USER_FETCHED,
            data=[u.model_dump(by_alias=True) for u in users],
            status_code=200
        )
    except Exception as e:
        return make_response(
            status=ResponseStatus.ERROR,
            http_status=HttpStatus.INTERNAL_SERVER_ERROR,
            message=str(e),
            status_code=500
        )
