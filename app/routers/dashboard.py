from datetime import date
from typing import Optional
from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session

from app.database.database import get_db
from app.models.user import User
from app.auth.oauth import get_current_user
from app.services.dashboard import (
    get_dashboard_summary,
    get_daily_dashboard,
    get_monthly_dashboard,
)
from app.schemas.dashboard import (
    DashboardSummaryResponse,
    DailyDashboardResponse,
    MonthlyDashboardResponse,
)

router = APIRouter(prefix="/dashboard", tags=["Dashboard"])


@router.get("", response_model=DashboardSummaryResponse)
def get_main_dashboard(
    start_date: Optional[date] = Query(None, description="Optional start date filter (YYYY-MM-DD)"),
    end_date: Optional[date] = Query(None, description="Optional end date filter (YYYY-MM-DD)"),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Retrieve overall financial dashboard metrics including Porter earnings, expenses, EMIs, and net balance."""
    return get_dashboard_summary(db=db, user_id=current_user.id, start_date=start_date, end_date=end_date)


@router.get("/daily", response_model=DailyDashboardResponse)
def get_daily_metrics(
    date: date = Query(default_factory=date.today, description="Target date (YYYY-MM-DD)"),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Retrieve daily dashboard breakdown for a specific date (e.g. 2026-08-24)."""
    return get_daily_dashboard(db=db, user_id=current_user.id, target_date=date)


@router.get("/monthly", response_model=MonthlyDashboardResponse)
def get_monthly_metrics(
    month: int = Query(..., ge=1, le=12, description="Month (1-12)"),
    year: int = Query(..., ge=2000, le=2100, description="Year (e.g. 2026)"),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Retrieve aggregated monthly dashboard figures (e.g. month=8, year=2026)."""
    return get_monthly_dashboard(db=db, user_id=current_user.id, month=month, year=year)
