from typing import Annotated
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, declared_attr
from db_handler.config import get_db_url
from datetime import datetime, timezone
from sqlalchemy import func 

DATABASE_URL = get_db_url()



class Base(DeclarativeBase):

    __abstract__ = True

    @declared_attr.directive
    def __tablename__(cls):
        return cls.__name__.lower() + "s"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    date_created: Mapped[datetime] = mapped_column(default=datetime.now(tz=timezone.utc), server_default=func.now())
