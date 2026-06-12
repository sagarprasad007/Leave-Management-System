from typing import Optional, List, Dict
from leave_service.app.domain.interfaces.i_leave_repository import ILeaveRepository
from leave_service.app.domain.models import LeaveBalance, LeaveRequest

class LeaveRepository(ILeaveRepository):
    def __init__(self):
        # Seed predefined users
        self._balances: Dict[str, LeaveBalance] = {
            "emp001": LeaveBalance(user_id="emp001"),
            "mgr001": LeaveBalance(user_id="mgr001")
        }
        self._requests: Dict[str, LeaveRequest] = {}

    def get_balance(self, user_id: str) -> Optional[LeaveBalance]:
        return self._balances.get(user_id)

    def initialize_balance(self, user_id: str) -> LeaveBalance:
        if user_id not in self._balances:
            self._balances[user_id] = LeaveBalance(user_id=user_id)
        return self._balances[user_id]

    def add_request(self, request: LeaveRequest) -> LeaveRequest:
        self._requests[request.leave_id] = request
        return request

    def get_request_by_id(self, leave_id: str) -> Optional[LeaveRequest]:
        return self._requests.get(leave_id)

    def update_request(self, request: LeaveRequest) -> LeaveRequest:
        self._requests[request.leave_id] = request
        return request

    def get_requests_by_user(self, user_id: str) -> List[LeaveRequest]:
        return [r for r in self._requests.values() if r.user_id == user_id]

    def get_requests_by_manager(self, manager_id: str) -> List[LeaveRequest]:
        return [r for r in self._requests.values() if r.reporting_manager_id == manager_id]

    def update_balance(self, balance: LeaveBalance) -> LeaveBalance:
        self._balances[balance.user_id] = balance
        return balance
