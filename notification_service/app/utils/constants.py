from enum import Enum

class HttpStatus(int, Enum):
    OK = 200
    INTERNAL_SERVER_ERROR = 500

class ResponseStatus(str, Enum):
    SUCCESS = "success"
    ERROR = "error"
