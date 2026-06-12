from fastapi import APIRouter, Depends, Request
from fastapi.responses import JSONResponse
from fastapi.encoders import jsonable_encoder
from typing import Optional

from leave_service.app.dtos.request.leave_init_request import LeaveInitRequest
from leave_service.app.dtos.request.leave_apply_request import LeaveApplyRequest
from leave_service.app.dtos.request.leave_approve_request import LeaveApproveRequest
from leave_service.app.services.interfaces.i_leave_service import ILeaveService
from leave_service.app.di import get_leave_service
from leave_service.app.utils.constants import HttpStatus, ResponseStatus
from leave_service.app.utils import success_messages, error_messages
from leave_service.app.utils.helper import validate_headers, validate_manager_role

router = APIRouter(prefix="/api/v1/leaves", tags=["Leave Management"])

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

@router.post("/balances/initialize")
async def initialize_balances(request: LeaveInitRequest, leave_service: ILeaveService = Depends(get_leave_service)):
    try:
        response_dto = leave_service.initialize_balances(request)
        return make_response(
            status=ResponseStatus.SUCCESS,
            http_status=HttpStatus.CREATED,
            message=success_messages.BALANCES_INITIALIZED.format(user_id=request.user_id),
            data=response_dto.model_dump(by_alias=True),
            status_code=201
        )
    except Exception as e:
        return make_response(
            status=ResponseStatus.ERROR,
            http_status=HttpStatus.INTERNAL_SERVER_ERROR,
            message=str(e),
            status_code=500
        )

@router.get("/balances")
async def get_balances(request: Request, leave_service: ILeaveService = Depends(get_leave_service)):
    try:
        user_id, _ = validate_headers(request.headers)
        response_dto = leave_service.get_balance(user_id)
        return make_response(
            status=ResponseStatus.SUCCESS,
            http_status=HttpStatus.OK,
            message=success_messages.BALANCES_RETRIEVED,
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

@router.post("/apply")
async def apply_leave(request: Request, body: LeaveApplyRequest, leave_service: ILeaveService = Depends(get_leave_service)):
    try:
        user_id, _ = validate_headers(request.headers)
        response_dto = leave_service.apply_leave(user_id, body)
        return make_response(
            status=ResponseStatus.SUCCESS,
            http_status=HttpStatus.CREATED,
            message=success_messages.LEAVE_APPLIED,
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

@router.post("/approve/{leave_id}")
async def approve_leave(request: Request, leave_id: str, body: LeaveApproveRequest, leave_service: ILeaveService = Depends(get_leave_service)):
    try:
        manager_id, manager_role = validate_headers(request.headers)
        validate_manager_role(manager_role)
        
        response_dto = leave_service.approve_reject_leave(manager_id, leave_id, body)
        msg = success_messages.LEAVE_APPROVED if body.status == "Approved" else success_messages.LEAVE_REJECTED
        return make_response(
            status=ResponseStatus.SUCCESS,
            http_status=HttpStatus.OK,
            message=msg,
            data=response_dto.model_dump(by_alias=True),
            status_code=200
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

@router.get("/history")
async def get_history(request: Request, status: Optional[str] = None, leave_service: ILeaveService = Depends(get_leave_service)):
    try:
        user_id, _ = validate_headers(request.headers)
        history = leave_service.get_history(user_id, status)
        return make_response(
            status=ResponseStatus.SUCCESS,
            http_status=HttpStatus.OK,
            message=success_messages.HISTORY_RETRIEVED,
            data=[h.model_dump(by_alias=True) for h in history],
            status_code=200
        )
    except Exception as e:
        return make_response(
            status=ResponseStatus.ERROR,
            http_status=HttpStatus.INTERNAL_SERVER_ERROR,
            message=str(e),
            status_code=500
        )

@router.get("/pending")
async def get_pending(request: Request, leave_service: ILeaveService = Depends(get_leave_service)):
    try:
        manager_id, manager_role = validate_headers(request.headers)
        validate_manager_role(manager_role)
        
        pending_requests = leave_service.get_pending_requests(manager_id)
        return make_response(
            status=ResponseStatus.SUCCESS,
            http_status=HttpStatus.OK,
            message=success_messages.HISTORY_RETRIEVED,
            data=[p.model_dump(by_alias=True) for p in pending_requests],
            status_code=200
        )
    except Exception as e:
        return make_response(
            status=ResponseStatus.ERROR,
            http_status=HttpStatus.INTERNAL_SERVER_ERROR,
            message=str(e),
            status_code=500
        )
