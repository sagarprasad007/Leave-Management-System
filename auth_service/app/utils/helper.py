import re
from fastapi import HTTPException
from auth_service.app.utils.error_messages import (
    INVALID_EMAIL_FORMAT, INVALID_PASSWORD, ROLE_INVALID, MISSING_HEADER
)
from auth_service.app.utils.constants import UserRole

EMAIL_REGEX = r"^[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+$"

def validate_email(email: str) -> None:
    if not email or not re.match(EMAIL_REGEX, email):
        raise ValueError(INVALID_EMAIL_FORMAT.format(email=email))

def validate_password(password: str) -> None:
    if not password or len(password) < 6:
        raise ValueError(INVALID_PASSWORD)

def validate_role(role: str) -> None:
    valid_roles = [r.value for r in UserRole]
    if role not in valid_roles:
        raise ValueError(ROLE_INVALID)

def validate_header(headers: dict, header_name: str) -> str:
    val = headers.get(header_name.lower()) or headers.get(header_name)
    if not val:
        raise HTTPException(
            status_code=400,
            detail=MISSING_HEADER.format(header_name=header_name)
        )
    return val
