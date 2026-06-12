import uuid
import logging
from typing import Optional, List

from leave_service.app.services.interfaces.i_leave_service import ILeaveService
from leave_service.app.domain.interfaces.i_leave_repository import ILeaveRepository
from leave_service.app.domain.models import LeaveRequest, LeaveBalance
from leave_service.app.dtos.request.leave_init_request import LeaveInitRequest
from leave_service.app.dtos.request.leave_apply_request import LeaveApplyRequest
from leave_service.app.dtos.request.leave_approve_request import LeaveApproveRequest
from leave_service.app.dtos.response.leave_balance_response import LeaveBalanceResponse
from leave_service.app.dtos.response.leave_request_response import LeaveRequestResponse
from leave_service.app.rabbitmq_client import publish_leave_event

from leave_service.app.utils.helper import validate_date_range, validate_leave_type
from leave_service.app.utils.constants import LeaveType, LeaveStatus
from leave_service.app.utils import error_messages, logger_messages

logger = logging.getLogger("leave_service")

class LeaveService(ILeaveService):
    def __init__(self, leave_repository: ILeaveRepository):
        self.leave_repo = leave_repository

    def initialize_balances(self, request: LeaveInitRequest) -> LeaveBalanceResponse:
        balance = self.leave_repo.initialize_balance(request.user_id)
        logger.info(logger_messages.BALANCES_ALLOCATED.format(
            user_id=request.user_id,
            casual=balance.casual_allocated,
            sick=balance.sick_allocated,
            privilege=balance.privilege_allocated
        ))
        return self._map_balance_response(balance)

    def get_balance(self, user_id: str) -> LeaveBalanceResponse:
        balance = self.leave_repo.get_balance(user_id)
        if not balance:
            raise ValueError(error_messages.USER_NOT_FOUND.format(user_id=user_id))
        return self._map_balance_response(balance)

    def apply_leave(self, user_id: str, request: LeaveApplyRequest) -> LeaveRequestResponse:
        # Validate details via helpers
        validate_leave_type(request.leave_type)
        validate_date_range(request.start_date, request.end_date)
        
        balance = self.leave_repo.get_balance(user_id)
        if not balance:
            # Auto-initialize balance if not present yet
            balance = self.leave_repo.initialize_balance(user_id)
            
        # 1. Check leave balance sufficiency
        remaining = 0
        if request.leave_type == LeaveType.CASUAL.value:
            remaining = balance.casual_remaining
        elif request.leave_type == LeaveType.SICK.value:
            remaining = balance.sick_remaining
        elif request.leave_type == LeaveType.PRIVILEGE.value:
            remaining = balance.privilege_remaining
            
        if request.number_of_days > remaining:
            raise ValueError(error_messages.INSUFFICIENT_BALANCE.format(
                leave_type=request.leave_type,
                remaining=remaining,
                requested=request.number_of_days
            ))
            
        # 2. Check for overlapping leave requests
        existing_requests = self.leave_repo.get_requests_by_user(user_id)
        for existing in existing_requests:
            if existing.status != LeaveStatus.REJECTED.value:
                # Overlap formula: start1 <= end2 AND start2 <= end1
                if request.start_date <= existing.end_date and existing.start_date <= request.end_date:
                    raise ValueError(error_messages.OVERLAPPING_LEAVE_REQUEST.format(
                        start_date=existing.start_date,
                        end_date=existing.end_date
                    ))
                    
        # 3. Create leave request
        leave_id = f"lv-{str(uuid.uuid4())[:8]}"
        new_request = LeaveRequest(
            leave_id=leave_id,
            user_id=user_id,
            leave_type=request.leave_type,
            start_date=request.start_date,
            end_date=request.end_date,
            number_of_days=request.number_of_days,
            reason=request.reason,
            status=LeaveStatus.PENDING.value,
            reporting_manager_id=request.reporting_manager
        )
        
        self.leave_repo.add_request(new_request)
        logger.info(logger_messages.LEAVE_REQUESTED.format(
            user_id=user_id,
            leave_type=request.leave_type,
            days=request.number_of_days,
            start_date=request.start_date,
            end_date=request.end_date
        ))
        
        # Publish event to RabbitMQ
        publish_leave_event(
            event_type="leave.applied",
            data=self._map_request_dict(new_request)
        )
        
        return self._map_request_response(new_request)

    def approve_reject_leave(self, manager_id: str, leave_id: str, request: LeaveApproveRequest) -> LeaveRequestResponse:
        leave_req = self.leave_repo.get_request_by_id(leave_id)
        if not leave_req:
            raise ValueError(error_messages.LEAVE_NOT_FOUND.format(leave_id=leave_id))
            
        if leave_req.status != LeaveStatus.PENDING.value:
            raise ValueError(error_messages.ALREADY_PROCESSED.format(status=leave_req.status))
            
        if leave_req.reporting_manager_id != manager_id:
            raise ValueError(error_messages.FORBIDDEN_ACTION)
            
        # Process decision
        target_status = request.status
        if target_status not in [LeaveStatus.APPROVED.value, LeaveStatus.REJECTED.value]:
            raise ValueError(f"Invalid approval status: {target_status}")
            
        if target_status == LeaveStatus.APPROVED.value:
            # Deduct leave balances
            balance = self.leave_repo.get_balance(leave_req.user_id)
            if not balance:
                balance = self.leave_repo.initialize_balance(leave_req.user_id)
                
            if leave_req.leave_type == LeaveType.CASUAL.value:
                balance.casual_used += leave_req.number_of_days
            elif leave_req.leave_type == LeaveType.SICK.value:
                balance.sick_used += leave_req.number_of_days
            elif leave_req.leave_type == LeaveType.PRIVILEGE.value:
                balance.privilege_used += leave_req.number_of_days
                
            self.leave_repo.update_balance(balance)
            leave_req.status = LeaveStatus.APPROVED.value
            event_type = "leave.approved"
        else:
            leave_req.status = LeaveStatus.REJECTED.value
            leave_req.comments = request.comments
            event_type = "leave.rejected"
            
        self.leave_repo.update_request(leave_req)
        logger.info(logger_messages.LEAVE_UPDATED.format(
            leave_id=leave_id,
            status=leave_req.status,
            manager_id=manager_id
        ))
        
        # Publish event to RabbitMQ
        publish_leave_event(
            event_type=event_type,
            data=self._map_request_dict(leave_req)
        )
        
        return self._map_request_response(leave_req)

    def get_history(self, user_id: str, status: Optional[str] = None) -> List[LeaveRequestResponse]:
        requests = self.leave_repo.get_requests_by_user(user_id)
        if status:
            requests = [r for r in requests if r.status.lower() == status.lower()]
        return [self._map_request_response(r) for r in requests]

    def get_pending_requests(self, manager_id: str) -> List[LeaveRequestResponse]:
        requests = self.leave_repo.get_requests_by_manager(manager_id)
        pending = [r for r in requests if r.status == LeaveStatus.PENDING.value]
        return [self._map_request_response(r) for r in pending]

    # Helper mapping functions
    def _map_balance_response(self, b: LeaveBalance) -> LeaveBalanceResponse:
        return LeaveBalanceResponse(
            user_id=b.user_id,
            casual_allocated=b.casual_allocated,
            casual_used=b.casual_used,
            casual_remaining=b.casual_remaining,
            sick_allocated=b.sick_allocated,
            sick_used=b.sick_used,
            sick_remaining=b.sick_remaining,
            privilege_allocated=b.privilege_allocated,
            privilege_used=b.privilege_used,
            privilege_remaining=b.privilege_remaining
        )

    def _map_request_response(self, r: LeaveRequest) -> LeaveRequestResponse:
        return LeaveRequestResponse(
            leave_id=r.leave_id,
            user_id=r.user_id,
            leave_type=r.leave_type,
            start_date=r.start_date,
            end_date=r.end_date,
            number_of_days=r.number_of_days,
            reason=r.reason,
            status=r.status,
            reporting_manager=r.reporting_manager_id,
            comments=r.comments
        )

    def _map_request_dict(self, r: LeaveRequest) -> dict:
        # Maps camelCase for RabbitMQ messaging payload
        return {
            "leaveId": r.leave_id,
            "userId": r.user_id,
            "leaveType": r.leave_type,
            "startDate": str(r.start_date),
            "endDate": str(r.end_date),
            "numberOfDays": r.number_of_days,
            "reason": r.reason,
            "status": r.status,
            "reportingManager": r.reporting_manager_id,
            "comments": r.comments
        }
