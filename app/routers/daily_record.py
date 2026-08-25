import math
from datetime import date
from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session
from sqlalchemy import desc, asc

from app.database.database import get_db
from app.models.user import User
from app.models.daily_record import DailyRecord
from app.auth.oauth import get_current_user
from app.schemas.daily_record import (
    DailyRecordCreate,
    DailyRecordUpdate,
    DailyRecordResponse,
    PaginatedDailyRecordResponse,
)

router = APIRouter(prefix="/records", tags=["Daily Financial Records (All-In-One)"])


@router.post("", response_model=DailyRecordResponse, status_code=status.HTTP_201_CREATED)
def create_daily_record(
    record_in: DailyRecordCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """
    Create a complete all-in-one daily financial entry.

    SECTION A — PORTER:
      • total_porter  = total daily Porter earnings
      • porter_cash   = cash component (part of total_porter)
      • porter_online = online component (part of total_porter)
      • chai_nasto    = tea/coffee riding expense (deducted from Porter)
      • petrol        = petrol expense (deducted from Porter)
      → porter_net = total_porter - chai_nasto - petrol

    SECTION B — OWN SHOP:
      • paytm         = shop earnings via Paytm
      • bharatpay     = shop earnings via BharatPe
      • paytm_emi     = EMI deducted from Paytm earnings
      • bharatpay_emi = EMI deducted from BharatPe earnings
      • daily_saving  = daily saving (default ₹50, deducted from BharatPe)
      → paytm_net     = paytm - paytm_emi
      → bharatpay_net = bharatpay - bharatpay_emi - daily_saving

    NET TOTAL = porter_net + paytm_net + bharatpay_net
    """
    record = DailyRecord(
        user_id       = current_user.id,
        date          = record_in.date,
        total_porter  = record_in.total_porter,
        porter_cash   = record_in.porter_cash,
        porter_online = record_in.porter_online,
        chai_nasto    = record_in.chai_nasto,
        petrol        = record_in.petrol,
        paytm         = record_in.paytm,
        bharatpay     = record_in.bharatpay,
        paytm_emi     = record_in.paytm_emi,
        bharatpay_emi = record_in.bharatpay_emi,
        daily_saving  = record_in.daily_saving,
        notes         = record_in.notes,
    )
    record.calculate_totals()
    db.add(record)
    db.commit()
    db.refresh(record)
    return record


@router.get("", response_model=PaginatedDailyRecordResponse)
def list_daily_records(
    start_date: Optional[date] = Query(None),
    end_date:   Optional[date] = Query(None),
    keyword:    Optional[str]  = Query(None),
    sort_by:    str            = Query("date"),
    sort_order: str            = Query("desc"),
    page:       int            = Query(1, ge=1),
    page_size:  int            = Query(20, ge=1, le=100),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """List all daily all-in-one financial records for the logged-in user."""
    query = db.query(DailyRecord).filter(DailyRecord.user_id == current_user.id)

    if start_date:
        query = query.filter(DailyRecord.date >= start_date)
    if end_date:
        query = query.filter(DailyRecord.date <= end_date)
    if keyword:
        query = query.filter(DailyRecord.notes.ilike(f"%{keyword}%"))

    sort_col = {
        "total_porter": DailyRecord.total_porter,
        "net_total":    DailyRecord.net_total,
        "paytm":        DailyRecord.paytm,
        "bharatpay":    DailyRecord.bharatpay,
    }.get(sort_by, DailyRecord.date)

    query = query.order_by(desc(sort_col) if sort_order.lower() == "desc" else asc(sort_col))

    total = query.count()
    items = query.offset((page - 1) * page_size).limit(page_size).all()

    return PaginatedDailyRecordResponse(
        items=items,
        total=total,
        page=page,
        page_size=page_size,
        total_pages=math.ceil(total / page_size) if total > 0 else 1,
    )


@router.get("/{id}", response_model=DailyRecordResponse)
def get_daily_record(
    id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Fetch a single daily record by ID (must belong to the logged-in user)."""
    record = (
        db.query(DailyRecord)
        .filter(DailyRecord.id == id, DailyRecord.user_id == current_user.id)
        .first()
    )
    if not record:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Daily record not found.")
    return record


@router.put("/{id}", response_model=DailyRecordResponse)
def update_daily_record(
    id: int,
    record_in: DailyRecordUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Update any field(s) of an existing daily record; all totals are recalculated automatically."""
    record = (
        db.query(DailyRecord)
        .filter(DailyRecord.id == id, DailyRecord.user_id == current_user.id)
        .first()
    )
    if not record:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Daily record not found.")

    for field, value in record_in.model_dump(exclude_unset=True).items():
        setattr(record, field, value)

    record.calculate_totals()
    db.commit()
    db.refresh(record)
    return record


@router.delete("/{id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_daily_record(
    id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Delete a daily financial record."""
    record = (
        db.query(DailyRecord)
        .filter(DailyRecord.id == id, DailyRecord.user_id == current_user.id)
        .first()
    )
    if not record:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Daily record not found.")

    db.delete(record)
    db.commit()
    return None
