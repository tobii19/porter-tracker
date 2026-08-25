import math
from datetime import date
from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session
from sqlalchemy import desc, asc

from app.database.database import get_db
from app.models.user import User
from app.models.expense import Expense
from app.auth.oauth import get_current_user
from app.schemas.expense import (
    ExpenseCreate,
    ExpenseUpdate,
    ExpenseResponse,
    PaginatedExpenseResponse,
)

router = APIRouter(prefix="/expense", tags=["Expense"])


@router.post("", response_model=ExpenseResponse, status_code=status.HTTP_201_CREATED)
def create_expense(
    expense_in: ExpenseCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Create a new expense entry (e.g. Chai Nasto, Petrol, GPay, BharatPe)."""
    expense = Expense(
        user_id=current_user.id,
        category=expense_in.category.lower().strip(),
        amount=expense_in.amount,
        payment_method=expense_in.payment_method.lower().strip(),
        description=expense_in.description,
        date=expense_in.date,
    )
    db.add(expense)
    db.commit()
    db.refresh(expense)
    return expense


@router.get("", response_model=PaginatedExpenseResponse)
def list_expenses(
    start_date: Optional[date] = Query(None, description="Filter from date (YYYY-MM-DD)"),
    end_date: Optional[date] = Query(None, description="Filter to date (YYYY-MM-DD)"),
    category: Optional[str] = Query(None, description="Filter by category (e.g. petrol, chai_nasto)"),
    payment_method: Optional[str] = Query(None, description="Filter by payment method (e.g. cash, gpay)"),
    keyword: Optional[str] = Query(None, description="Search description keyword"),
    sort_by: str = Query("date", description="Sort by field: 'date' or 'amount'"),
    sort_order: str = Query("desc", description="Sort order: 'asc' or 'desc'"),
    page: int = Query(1, ge=1, description="Page number"),
    page_size: int = Query(10, ge=1, le=100, description="Items per page"),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """List expenses for authenticated user with category/payment filters, sorting, and pagination."""
    query = db.query(Expense).filter(Expense.user_id == current_user.id)

    if start_date:
        query = query.filter(Expense.date >= start_date)
    if end_date:
        query = query.filter(Expense.date <= end_date)
    if category:
        query = query.filter(Expense.category.ilike(f"%{category.strip()}%"))
    if payment_method:
        query = query.filter(Expense.payment_method.ilike(f"%{payment_method.strip()}%"))
    if keyword:
        query = query.filter(Expense.description.ilike(f"%{keyword}%"))

    # Sorting
    sort_column = Expense.amount if sort_by == "amount" else Expense.date
    query = query.order_by(desc(sort_column) if sort_order.lower() == "desc" else asc(sort_column))

    total = query.count()
    items = query.offset((page - 1) * page_size).limit(page_size).all()
    total_pages = math.ceil(total / page_size) if total > 0 else 1

    return PaginatedExpenseResponse(
        items=items,
        total=total,
        page=page,
        page_size=page_size,
        total_pages=total_pages,
    )


@router.get("/search", response_model=PaginatedExpenseResponse)
def search_expenses(
    keyword: str = Query(..., description="Search keyword in description, category, or payment method"),
    page: int = Query(1, ge=1),
    page_size: int = Query(10, ge=1, le=100),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Search expense records by keyword."""
    query = db.query(Expense).filter(
        Expense.user_id == current_user.id,
        (
            Expense.description.ilike(f"%{keyword}%")
            | Expense.category.ilike(f"%{keyword}%")
            | Expense.payment_method.ilike(f"%{keyword}%")
        ),
    ).order_by(desc(Expense.date))

    total = query.count()
    items = query.offset((page - 1) * page_size).limit(page_size).all()
    total_pages = math.ceil(total / page_size) if total > 0 else 1

    return PaginatedExpenseResponse(
        items=items,
        total=total,
        page=page,
        page_size=page_size,
        total_pages=total_pages,
    )


@router.get("/{id}", response_model=ExpenseResponse)
def get_expense(
    id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Get a single expense record by ID."""
    expense = db.query(Expense).filter(Expense.id == id, Expense.user_id == current_user.id).first()
    if not expense:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Expense record not found.")
    return expense


@router.put("/{id}", response_model=ExpenseResponse)
def update_expense(
    id: int,
    expense_in: ExpenseUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Update an existing expense record."""
    expense = db.query(Expense).filter(Expense.id == id, Expense.user_id == current_user.id).first()
    if not expense:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Expense record not found.")

    update_data = expense_in.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        if field in ["category", "payment_method"] and value:
            setattr(expense, field, value.lower().strip())
        else:
            setattr(expense, field, value)

    db.commit()
    db.refresh(expense)
    return expense


@router.delete("/{id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_expense(
    id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Delete an expense record."""
    expense = db.query(Expense).filter(Expense.id == id, Expense.user_id == current_user.id).first()
    if not expense:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Expense record not found.")

    db.delete(expense)
    db.commit()
    return None
