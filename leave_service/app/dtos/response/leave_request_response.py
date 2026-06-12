import datetime
from typing import Optional
from leave_service.app.dtos.request.leave_apply_request import CamelModel

class LeaveRequestResponse(CamelModel):
    leave_id: str
    user_id: str
    leave_type: str
    start_date: datetime.date
    end_date: datetime.date
    number_of_days: int
    reason: str
    status: str
    reporting_manager: str
    comments: Optional[str] = None
