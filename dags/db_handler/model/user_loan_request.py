from sqlalchemy.orm import Mapped, mapped_column
from sqlalchemy import ForeignKey, func
from enum import Enum
from datetime import datetime
from db_handler.base import Base


class LoanIntent(str, Enum):
    personal = 'personal'
    education = 'education'
    medical = 'medical'
    venture = 'venture'
    homeimprovement = 'homeimprovement'
    debtconsolidation ='debtconsolidation'

class RequestStatus(str, Enum):
    accepted = "accepted"
    rejected = "rejected"
    processed = "processed"

class UserLoanRequest(Base):
    __tablename__ = "user_loan_requests"

    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"))
    loan_amount: Mapped[float]
    loan_intent: Mapped[LoanIntent] = mapped_column(default=LoanIntent.personal, server_default=LoanIntent.personal)
    loan_percent_income: Mapped[float | None]
    status: Mapped[RequestStatus] = mapped_column(default=RequestStatus.processed, server_default=RequestStatus.processed)
    date_closed: Mapped[datetime | None]
    date_updated: Mapped[datetime | None]
