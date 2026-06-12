import datetime
from fastapi import HTTPException
from leave_service.app.utils.error_messages import (
    INVALID_DATE_RANGE, MISSING_HEADER, FORBIDDEN_ACTION, UNAUTHORIZED_ACCESS
)
from leave_service.app.utils.constants import LeaveType, Headers, UserRole

def validate_date_range(start_date: datetime.date, end_date: datetime.date) -> None:
    today = datetime.date.today()
    if start_date < today:
        raise ValueError(INVALID_DATE_RANGE)
    if start_date > end_date:
        raise ValueError(INVALID_DATE_RANGE)

def validate_leave_type(leave_type: str) -> None:
    valid_types = [t.value for t in LeaveType]
    if leave_type not in valid_types:
        raise ValueError(f"Invalid Leave Type: {leave_type}. Choose from {valid_types}.")

def validate_headers(headers: dict) -> tuple:
    user_id = headers.get(Headers.USER_ID.value.lower()) or headers.get(Headers.USER_ID.value)
    user_role = headers.get(Headers.USER_ROLE.value.lower()) or headers.get(Headers.USER_ROLE.value)
    
    if not user_id or not user_role:
        raise HTTPException(
            status_code=401,
            detail=UNAUTHORIZED_ACCESS
        )
    return user_id, user_role

def validate_manager_role(role: str) -> None:
    if role != UserRole.MANAGER.value:
        raise HTTPException(
            status_code=430,  # Or standard 403 Forbidden
            detail=FORBIDDEN_ACTION
        )
