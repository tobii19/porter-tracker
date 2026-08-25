import math
from datetime import date
from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session
from sqlalchemy import desc, asc

from app.database.database import get_db
from app.models.user import User
from app.models.emi import EMIPayment
from app.auth.oauth import get_current_user
from app.schemas.emi import (
    EMICreate,
    EMIUpdate,
    EMIResponse,
    PaginatedEMIResponse,
)

router = APIRouter(prefix="/emi", tags=["EMI Payments"])


@router.post("", response_model=EMIResponse, status_code=status.HTTP_201_CREATED)
def create_emi(
    emi_in: EMICreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Record a new EMI payment (e.g. GPay EMI, BharatPe EMI)."""
    emi = EMIPayment(
        user_id=current_user.id,
        platform=emi_in.platform.lower().strip(),
        amount=emi_in.amount,
        description=emi_in.description,
        date=emi_in.date,
    )
    db.add(emi)
    db.commit()
    db.refresh(emi)
    return emi


@router.get("", response_model=PaginatedEMIResponse)
def list_emis(
    start_date: Optional[date] = Query(None, description="Filter from date (YYYY-MM-DD)"),
    end_date: Optional[date] = Query(None, description="Filter to date (YYYY-MM-DD)"),
    platform: Optional[str] = Query(None, description="Filter by EMI platform (e.g. gpay, bharatpay)"),
    keyword: Optional[str] = Query(None, description="Search description keyword"),
    sort_by: str = Query("date", description="Sort by field: 'date' or 'amount'"),
    sort_order: str = Query("desc", description="Sort order: 'asc' or 'desc'"),
    page: int = Query(1, ge=1, description="Page number"),
    page_size: int = Query(10, ge=1, le=100, description="Items per page"),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """List EMI records for authenticated user with filtering, pagination, and sorting."""
    query = db.query(EMIPayment).filter(EMIPayment.user_id == current_user.id)

    if start_date:
        query = query.filter(EMIPayment.date >= start_date)
    if end_date:
        query = query.filter(EMIPayment.date <= end_date)
    if platform:
        query = query.filter(EMIPayment.platform.ilike(f"%{platform.strip()}%"))
    if keyword:
        query = query.filter(EMIPayment.description.ilike(f"%{keyword}%"))

    # Sorting
    sort_column = EMIPayment.amount if sort_by == "amount" else EMIPayment.date
    query = query.order_by(desc(sort_column) if sort_order.lower() == "desc" else asc(sort_column))

    total = query.count()
    items = query.offset((page - 1) * page_size).limit(page_size).all()
    total_pages = math.ceil(total / page_size) if total > 0 else 1

    return PaginatedEMIResponse(
        items=items,
        total=total,
        page=page,
        page_size=page_size,
        total_pages=total_pages,
    )


@router.get("/search", response_model=PaginatedEMIResponse)
def search_emis(
    keyword: str = Query(..., description="Search keyword in description or platform"),
    page: int = Query(1, ge=1),
    page_size: int = Query(10, ge=1, le=100),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Search EMI records by keyword."""
    query = db.query(EMIPayment).filter(
        EMIPayment.user_id == current_user.id,
        (EMIPayment.description.ilike(f"%{keyword}%") | EMIPayment.platform.ilike(f"%{keyword}%")),
    ).order_by(desc(EMIPayment.date))

    total = query.count()
    items = query.offset((page - 1) * page_size).limit(page_size).all()
    total_pages = math.ceil(total / page_size) if total > 0 else 1

    return PaginatedEMIResponse(
        items=items,
        total=total,
        page=page,
        page_size=page_size,
        total_pages=total_pages,
    )


@router.get("/{id}", response_model=EMIResponse)
def get_emi(
    id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Get a single EMI record by ID."""
    emi = db.query(EMIPayment).filter(EMIPayment.id == id, EMIPayment.user_id == current_user.id).first()
    if not emi:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="EMI record not found.")
    return emi


@router.put("/{id}", response_model=EMIResponse)
def update_emi(
    id: int,
    emi_in: EMIUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Update an EMI record."""
    emi = db.query(EMIPayment).filter(EMIPayment.id == id, EMIPayment.user_id == current_user.id).first()
    if not emi:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="EMI record not found.")

    update_data = emi_in.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        if field == "platform" and value:
            setattr(emi, field, value.lower().strip())
        else:
            setattr(emi, field, value)

    db.commit()
    db.refresh(emi)
    return emi


@router.delete("/{id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_emi(
    id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Delete an EMI record."""
    emi = db.query(EMIPayment).filter(EMIPayment.id == id, EMIPayment.user_id == current_user.id).first()
    if not emi:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="EMI record not found.")

    db.delete(emi)
    db.commit()
    return None
