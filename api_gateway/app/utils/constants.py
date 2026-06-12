from enum import Enum

class HttpStatus(int, Enum):
    OK = 200
    CREATED = 201
    BAD_REQUEST = 400
    UNAUTHORIZED = 401
    FORBIDDEN = 403
    NOT_FOUND = 404
    SERVICE_UNAVAILABLE = 503
    INTERNAL_SERVER_ERROR = 500

class ResponseStatus(str, Enum):
    SUCCESS = "success"
    ERROR = "error"

class ServiceNames(str, Enum):
    AUTH_SERVICE = "auth-service"
    LEAVE_SERVICE = "leave-service"

class Headers(str, Enum):
    CORRELATION_ID = "X-Correlation-ID"
    USER_ID = "X-User-Id"
    USER_ROLE = "X-User-Role"
    AUTHORIZATION = "Authorization"
