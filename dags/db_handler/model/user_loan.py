from sqlalchemy.orm import Mapped, mapped_column
from sqlalchemy import ForeignKey, func 
from db_handler.base import Base
from datetime import datetime

class UserLoan(Base):
    __tablename__ = "user_loan"

    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"))
    loan_amount: Mapped[int]  
    loan_request_id: Mapped[int] = mapped_column(ForeignKey("user_loan_requests.id"), onupdate="CASCADE")
    loan_int_rate: Mapped[int]
    date_closed: Mapped[datetime | None]
    date_due: Mapped[datetime]
    
