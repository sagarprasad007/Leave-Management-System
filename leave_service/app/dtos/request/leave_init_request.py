from leave_service.app.dtos.request.leave_apply_request import CamelModel

class LeaveInitRequest(CamelModel):
    user_id: str
