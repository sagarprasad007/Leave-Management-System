import datetime
from pydantic import BaseModel
from typing import Optional

class LeaveBalance(BaseModel):
    user_id: str
    casual_allocated: int = 12
    casual_used: int = 0
    sick_allocated: int = 10
    sick_used: int = 0
    privilege_allocated: int = 15
    privilege_used: int = 0

    @property
    def casual_remaining(self) -> int:
        return self.casual_allocated - self.casual_used

    @property
    def sick_remaining(self) -> int:
        return self.sick_allocated - self.sick_used

    @property
    def privilege_remaining(self) -> int:
        return self.privilege_allocated - self.privilege_used

class LeaveRequest(BaseModel):
    leave_id: str
    user_id: str
    leave_type: str
    start_date: datetime.date
    end_date: datetime.date
    number_of_days: int
    reason: str
    status: str  # Pending, Approved, Rejected
    reporting_manager_id: str
    comments: Optional[str] = None
