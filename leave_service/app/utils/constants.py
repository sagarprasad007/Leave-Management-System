from enum import Enum

class HttpStatus(int, Enum):
    OK = 200
    CREATED = 201
    BAD_REQUEST = 400
    UNAUTHORIZED = 401
    FORBIDDEN = 403
    NOT_FOUND = 404
    INTERNAL_SERVER_ERROR = 500

class ResponseStatus(str, Enum):
    SUCCESS = "success"
    ERROR = "error"

class LeaveType(str, Enum):
    SICK = "Sick Leave"
    CASUAL = "Casual Leave"
    PRIVILEGE = "Privilege Leave"

class LeaveStatus(str, Enum):
    PENDING = "Pending"
    APPROVED = "Approved"
    REJECTED = "Rejected"

class Headers(str, Enum):
    CORRELATION_ID = "X-Correlation-ID"
    USER_ID = "X-User-Id"
    USER_ROLE = "X-User-Role"

class UserRole(str, Enum):
    EMPLOYEE = "Employee"
    MANAGER = "Manager"
