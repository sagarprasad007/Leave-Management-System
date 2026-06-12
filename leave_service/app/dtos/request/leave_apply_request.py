import datetime
from pydantic import BaseModel, ConfigDict
from pydantic.alias_generators import to_camel

class CamelModel(BaseModel):
    model_config = ConfigDict(
        alias_generator=to_camel,
        populate_by_name=True,
        from_attributes=True
    )

class LeaveApplyRequest(CamelModel):
    leave_type: str
    start_date: datetime.date
    end_date: datetime.date
    number_of_days: int
    reason: str
    reporting_manager: str
