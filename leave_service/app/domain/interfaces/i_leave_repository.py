from abc import ABC, abstractmethod
from typing import Optional, List
from leave_service.app.domain.models import LeaveBalance, LeaveRequest

class ILeaveRepository(ABC):
    @abstractmethod
    def get_balance(self, user_id: str) -> Optional[LeaveBalance]:
        pass

    @abstractmethod
    def initialize_balance(self, user_id: str) -> LeaveBalance:
        pass

    @abstractmethod
    def add_request(self, request: LeaveRequest) -> LeaveRequest:
        pass

    @abstractmethod
    def get_request_by_id(self, leave_id: str) -> Optional[LeaveRequest]:
        pass

    @abstractmethod
    def update_request(self, request: LeaveRequest) -> LeaveRequest:
        pass

    @abstractmethod
    def get_requests_by_user(self, user_id: str) -> List[LeaveRequest]:
        pass

    @abstractmethod
    def get_requests_by_manager(self, manager_id: str) -> List[LeaveRequest]:
        pass

    @abstractmethod
    def update_balance(self, balance: LeaveBalance) -> LeaveBalance:
        pass
