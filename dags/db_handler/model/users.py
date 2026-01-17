from db_handler.base import Base
from sqlalchemy.orm import Mapped, mapped_column
from sqlalchemy import ForeignKey
from datetime import date
from enum import Enum


class Gender(str, Enum):
    male = "male"
    female = "female"


class EducationLevel(str, Enum):
    master = "master"
    high_school = "high_school"
    bachelor = "bachelor"
    associate = "associate"
    doctorate = "doctorate"


class HomeOwership(str, Enum):
    rent = "rent" 
    own = "own"
    mortgage = "mortgage"
    other = "other"




class User(Base):
    first_name: Mapped[str]
    last_name: Mapped[str]
    phone_number: Mapped[str] = mapped_column(unique=True)
    birth_date: Mapped[date]
    gender: Mapped[Gender]

    def __repr__(self):
        return f"User({self.id}, {self.first_name}, {self.last_name})"


class UserInfo(Base):
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"))
    annual_income: Mapped[int | None]
    emp_exp: Mapped[int | None]
    home_ownership: Mapped[HomeOwership | None]
    education: Mapped[EducationLevel | None]
    credit_score: Mapped[int]
