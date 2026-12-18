from datetime import datetime

from pydantic import BaseModel, ConfigDict

from app.models.loan import LoanStatus


class LoanCreate(BaseModel):
    book_id: int


class LoanResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    student_id: int
    book_id: int
    status: LoanStatus
    reserved_at: datetime
    issued_at: datetime | None
    due_date: datetime | None
    returned_at: datetime | None
