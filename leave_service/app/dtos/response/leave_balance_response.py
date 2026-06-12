from leave_service.app.dtos.request.leave_apply_request import CamelModel

class LeaveBalanceResponse(CamelModel):
    user_id: str
    casual_allocated: int
    casual_used: int
    casual_remaining: int
    sick_allocated: int
    sick_used: int
    sick_remaining: int
    privilege_allocated: int
    privilege_used: int
    privilege_remaining: int
