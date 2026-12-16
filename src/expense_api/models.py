import datetime

from sqlmodel import Field, SQLModel


class ExpenseBase(SQLModel):
    amount: float = Field(gt=0)
    category: str = Field(min_length=1, index=True)
    description: str | None = None
    date: datetime.date


class Expense(ExpenseBase, table=True):
    id: int | None = Field(default=None, primary_key=True)


class ExpenseCreate(ExpenseBase):
    pass


class ExpenseRead(ExpenseBase):
    id: int
