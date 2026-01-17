from sqlalchemy.orm import Mapped, mapped_column
from sqlalchemy import ForeignKey
from db_handler.base import Base
from uuid import UUID
class LoanPredict(Base):
    __tablename__ = "loan_predictions"

    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"))
    loan_request_id: Mapped[int] = mapped_column(ForeignKey("user_loan_requests.id"))
    prob: Mapped[float]
    model_guid: Mapped[UUID]

