from collections.abc import Sequence
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status
from sqlmodel import Session, select

from expense_api.db import get_session
from expense_api.models import Expense, ExpenseCreate, ExpenseRead

router = APIRouter(prefix="/expenses", tags=["expenses"])

SessionDep = Annotated[Session, Depends(get_session)]


@router.post("", response_model=ExpenseRead, status_code=status.HTTP_201_CREATED)
def create_expense(expense_in: ExpenseCreate, session: SessionDep) -> Expense:
    expense = Expense.model_validate(expense_in)
    session.add(expense)
    session.commit()
    session.refresh(expense)
    return expense


@router.get("", response_model=list[ExpenseRead])
def list_expenses(
    session: SessionDep,
    category: str | None = None,
) -> Sequence[Expense]:
    statement = select(Expense)
    if category is not None:
        statement = statement.where(Expense.category == category)
    return session.exec(statement).all()


@router.get("/{expense_id}", response_model=ExpenseRead)
def get_expense(expense_id: int, session: SessionDep) -> Expense:
    expense = session.get(Expense, expense_id)
    if expense is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Expense not found",
        )
    return expense
