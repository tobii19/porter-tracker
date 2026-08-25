import math
from datetime import date
from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session
from sqlalchemy import desc, asc

from app.database.database import get_db
from app.models.user import User
from app.models.income import Income
from app.auth.oauth import get_current_user
from app.schemas.income import (
    IncomeCreate,
    IncomeUpdate,
    IncomeResponse,
    PaginatedIncomeResponse,
)

router = APIRouter(prefix="/income", tags=["Income"])


@router.post("", response_model=IncomeResponse, status_code=status.HTTP_201_CREATED)
def create_income(
    income_in: IncomeCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Create a new Porter earnings / income record."""
    income = Income(
        user_id=current_user.id,
        amount=income_in.amount,
        source=income_in.source,
        description=income_in.description,
        date=income_in.date,
    )
    db.add(income)
    db.commit()
    db.refresh(income)
    return income


@router.get("", response_model=PaginatedIncomeResponse)
def list_income(
    start_date: Optional[date] = Query(None, description="Filter from date (YYYY-MM-DD)"),
    end_date: Optional[date] = Query(None, description="Filter to date (YYYY-MM-DD)"),
    source: Optional[str] = Query(None, description="Filter by source (e.g. porter)"),
    keyword: Optional[str] = Query(None, description="Search description keyword"),
    sort_by: str = Query("date", description="Sort by field: 'date' or 'amount'"),
    sort_order: str = Query("desc", description="Sort order: 'asc' or 'desc'"),
    page: int = Query(1, ge=1, description="Page number"),
    page_size: int = Query(10, ge=1, le=100, description="Items per page"),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """List income records for the authenticated user with filtering, search, sorting and pagination."""
    query = db.query(Income).filter(Income.user_id == current_user.id)

    if start_date:
        query = query.filter(Income.date >= start_date)
    if end_date:
        query = query.filter(Income.date <= end_date)
    if source:
        query = query.filter(Income.source.ilike(f"%{source}%"))
    if keyword:
        query = query.filter(Income.description.ilike(f"%{keyword}%"))

    # Sorting
    sort_column = Income.amount if sort_by == "amount" else Income.date
    query = query.order_by(desc(sort_column) if sort_order.lower() == "desc" else asc(sort_column))

    total = query.count()
    items = query.offset((page - 1) * page_size).limit(page_size).all()
    total_pages = math.ceil(total / page_size) if total > 0 else 1

    return PaginatedIncomeResponse(
        items=items,
        total=total,
        page=page,
        page_size=page_size,
        total_pages=total_pages,
    )


@router.get("/search", response_model=PaginatedIncomeResponse)
def search_income(
    keyword: str = Query(..., description="Search keyword in description or source"),
    page: int = Query(1, ge=1),
    page_size: int = Query(10, ge=1, le=100),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Search income records by keyword in description or source."""
    query = db.query(Income).filter(
        Income.user_id == current_user.id,
        (Income.description.ilike(f"%{keyword}%") | Income.source.ilike(f"%{keyword}%")),
    ).order_by(desc(Income.date))

    total = query.count()
    items = query.offset((page - 1) * page_size).limit(page_size).all()
    total_pages = math.ceil(total / page_size) if total > 0 else 1

    return PaginatedIncomeResponse(
        items=items,
        total=total,
        page=page,
        page_size=page_size,
        total_pages=total_pages,
    )


@router.get("/{id}", response_model=IncomeResponse)
def get_income(
    id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Get a specific income record by ID."""
    income = db.query(Income).filter(Income.id == id, Income.user_id == current_user.id).first()
    if not income:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Income record not found.")
    return income


@router.put("/{id}", response_model=IncomeResponse)
def update_income(
    id: int,
    income_in: IncomeUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Update a specific income record."""
    income = db.query(Income).filter(Income.id == id, Income.user_id == current_user.id).first()
    if not income:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Income record not found.")

    update_data = income_in.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(income, field, value)

    db.commit()
    db.refresh(income)
    return income


@router.delete("/{id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_income(
    id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Delete an income record."""
    income = db.query(Income).filter(Income.id == id, Income.user_id == current_user.id).first()
    if not income:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Income record not found.")

    db.delete(income)
    db.commit()
    return None
