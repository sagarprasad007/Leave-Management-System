from auth_service.app.dtos.request.login_request import CamelModel

class LoginResponse(CamelModel):
    access_token: str
    token_type: str = "Bearer"
