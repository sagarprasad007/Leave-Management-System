from typing import Optional
from leave_service.app.dtos.request.leave_apply_request import CamelModel

class LeaveApproveRequest(CamelModel):
    status: str
    comments: Optional[str] = None
