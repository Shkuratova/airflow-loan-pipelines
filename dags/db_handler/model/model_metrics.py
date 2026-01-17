from sqlalchemy.orm import Mapped, mapped_column
from db_handler.base import Base

class ModelMetrics(Base):
    __tablename__ = "model_metrics"

    model_guid: Mapped[str]
    selection: Mapped[str]
    precision: Mapped[float]
    recall: Mapped[float]
    f1: Mapped[float]
    accuracy: Mapped[float]
    