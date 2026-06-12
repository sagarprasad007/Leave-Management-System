from leave_service.app.domain.repositories.leave_repository import LeaveRepository
from leave_service.app.domain.interfaces.i_leave_repository import ILeaveRepository
from leave_service.app.services.leave_service import LeaveService
from leave_service.app.services.interfaces.i_leave_service import ILeaveService

# Define singletons for in-memory life cycle
_leave_repository: ILeaveRepository = LeaveRepository()
_leave_service: ILeaveService = LeaveService(_leave_repository)

def get_leave_repository() -> ILeaveRepository:
    return _leave_repository

def get_leave_service() -> ILeaveService:
    return _leave_service
