import uuid
import jwt
import httpx
import logging
from fastapi import APIRouter, Request, Response
from fastapi.responses import JSONResponse

from api_gateway.app.config import Config
from api_gateway.app.circuit_breaker import get_breaker
from api_gateway.app.consul_client import resolve_service
from api_gateway.app.utils.constants import HttpStatus, ResponseStatus, Headers, ServiceNames
from api_gateway.app.utils import error_messages, logger_messages

router = APIRouter()
logger = logging.getLogger("gateway")

def make_response(status: ResponseStatus, http_status: HttpStatus, message: str, data: dict = None, status_code: int = 200) -> JSONResponse:
    return JSONResponse(
        status_code=status_code,
        content={
            "status": status.value,
            "httpStatus": http_status.value,
            "message": message,
            "data": data or {}
        }
    )

@router.api_route("/{path:path}", methods=["GET", "POST", "PUT", "DELETE", "PATCH"])
async def gateway_proxy(request: Request, path: str):
    correlation_id = request.headers.get(Headers.CORRELATION_ID.value) or str(uuid.uuid4())
    
    # 1. Determine downstream service
    if path.startswith("api/v1/auth") or path.startswith("auth"):
        service_name = ServiceNames.AUTH_SERVICE.value
        requires_auth = False
    elif path.startswith("api/v1/leaves") or path.startswith("leaves"):
        service_name = ServiceNames.LEAVE_SERVICE.value
        requires_auth = True
    else:
        return make_response(
            ResponseStatus.ERROR,
            HttpStatus.NOT_FOUND,
            error_messages.ROUTE_NOT_FOUND,
            status_code=404
        )

    # 2. Check JWT Auth if required
    user_id = None
    user_role = None
    if requires_auth:
        auth_header = request.headers.get(Headers.AUTHORIZATION.value)
        if not auth_header or not auth_header.startswith("Bearer "):
            return make_response(
                ResponseStatus.ERROR,
                HttpStatus.UNAUTHORIZED,
                error_messages.UNAUTHORIZED_ACCESS,
                status_code=401
            )
        
        token = auth_header.split(" ")[1]
        try:
            payload = jwt.decode(token, Config.JWT_SECRET, algorithms=[Config.JWT_ALGORITHM])
            user_id = payload.get("userId")
            user_role = payload.get("role")
            if not user_id or not user_role:
                raise jwt.InvalidTokenError()
        except jwt.ExpiredSignatureError:
            return make_response(
                ResponseStatus.ERROR,
                HttpStatus.UNAUTHORIZED,
                error_messages.TOKEN_EXPIRED,
                status_code=401
            )
        except jwt.InvalidTokenError:
            return make_response(
                ResponseStatus.ERROR,
                HttpStatus.UNAUTHORIZED,
                error_messages.TOKEN_INVALID,
                status_code=401
            )

    # 3. Check Circuit Breaker
    breaker = get_breaker(service_name)
    if not breaker.allow_request():
        logger.warning(logger_messages.CIRCUIT_STATE.format(service_name=service_name, state=breaker.state))
        return make_response(
            ResponseStatus.ERROR,
            HttpStatus.SERVICE_UNAVAILABLE,
            error_messages.CIRCUIT_OPEN.format(service_name=service_name),
            status_code=503
        )

    # 4. Resolve downsteam URL via Consul
    try:
        service_url = await resolve_service(service_name)
    except Exception as e:
        breaker.record_failure()
        logger.error(logger_messages.GATEWAY_EXCEPTION.format(error_details=str(e)))
        return make_response(
            ResponseStatus.ERROR,
            HttpStatus.SERVICE_UNAVAILABLE,
            error_messages.SERVICE_DOWN.format(service_name=service_name),
            status_code=503
        )

    # 5. Forward request
    target_url = f"{service_url}/{path}"
    logger.info(logger_messages.REQUEST_FORWARD.format(method=request.method, url=target_url, correlation_id=correlation_id))
    
    # Clone headers and inject transaction context
    headers = dict(request.headers)
    headers[Headers.CORRELATION_ID.value] = correlation_id
    if user_id:
        headers[Headers.USER_ID.value] = str(user_id)
    if user_role:
        headers[Headers.USER_ROLE.value] = str(user_role)
    
    # Strip Host header to allow standard HTTP proxying
    headers.pop("host", None)
    
    body = await request.body()
    params = dict(request.query_params)
    
    try:
        async with httpx.AsyncClient(timeout=10.0) as client:
            downstream_response = await client.request(
                method=request.method,
                url=target_url,
                headers=headers,
                params=params,
                content=body
            )
        
        # Successful response triggers breaker health reset
        breaker.record_success()
        
        # Expose response with the exact schema matching downstream
        return Response(
            content=downstream_response.content,
            status_code=downstream_response.status_code,
            headers=dict(downstream_response.headers)
        )
        
    except httpx.RequestError as e:
        breaker.record_failure()
        logger.error(f"Downstream communication failure with {target_url}: {str(e)}")
        return make_response(
            ResponseStatus.ERROR,
            HttpStatus.SERVICE_UNAVAILABLE,
            error_messages.SERVICE_DOWN.format(service_name=service_name),
            status_code=503
        )
