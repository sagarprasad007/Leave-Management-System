from abc import ABC, abstractmethod
from typing import Optional, List
from leave_service.app.dtos.request.leave_init_request import LeaveInitRequest
from leave_service.app.dtos.request.leave_apply_request import LeaveApplyRequest
from leave_service.app.dtos.request.leave_approve_request import LeaveApproveRequest
from leave_service.app.dtos.response.leave_balance_response import LeaveBalanceResponse
from leave_service.app.dtos.response.leave_request_response import LeaveRequestResponse

class ILeaveService(ABC):
    @abstractmethod
    def initialize_balances(self, request: LeaveInitRequest) -> LeaveBalanceResponse:
        pass

    @abstractmethod
    def get_balance(self, user_id: str) -> LeaveBalanceResponse:
        pass

    @abstractmethod
    def apply_leave(self, user_id: str, request: LeaveApplyRequest) -> LeaveRequestResponse:
        pass

    @abstractmethod
    def approve_reject_leave(self, manager_id: str, leave_id: str, request: LeaveApproveRequest) -> LeaveRequestResponse:
        pass

    @abstractmethod
    def get_history(self, user_id: str, status: Optional[str] = None) -> List[LeaveRequestResponse]:
        pass

    @abstractmethod
    def get_pending_requests(self, manager_id: str) -> List[LeaveRequestResponse]:
        pass
