from datetime import date
from typing import Optional
from fastapi import APIRouter, Depends, Query, status
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session

from app.database.database import get_db
from app.models.user import User
from app.auth.oauth import get_current_user
from app.services.reports import (
    get_category_report,
    get_income_expense_report,
    get_payment_method_report,
    get_date_range_report,
    generate_excel_report,
    generate_pdf_report,
)
from app.schemas.reports import (
    CategoryReportResponse,
    IncomeExpenseReportResponse,
    PaymentMethodReportResponse,
    DateRangeReportResponse,
)

router = APIRouter(prefix="/reports", tags=["Reports & Analytics"])


@router.get("/categories", response_model=CategoryReportResponse)
def get_categories_report(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Get total expenses broken down by category."""
    return get_category_report(db=db, user_id=current_user.id)


@router.get("/income-expense", response_model=IncomeExpenseReportResponse)
def get_income_vs_expense(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Get high level comparison of total Income vs Expenses vs EMI vs Net earnings."""
    return get_income_expense_report(db=db, user_id=current_user.id)


@router.get("/payment-method", response_model=PaymentMethodReportResponse)
def get_payment_methods(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Get total expenses broken down by payment method (cash, gpay, bharatpay, etc.)."""
    return get_payment_method_report(db=db, user_id=current_user.id)


@router.get("/date-range", response_model=DateRangeReportResponse)
def get_date_range_analytics(
    start_date: date = Query(..., description="Start Date (YYYY-MM-DD)"),
    end_date: date = Query(..., description="End Date (YYYY-MM-DD)"),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Get complete financial summary for a custom date range."""
    return get_date_range_report(db=db, user_id=current_user.id, start_date=start_date, end_date=end_date)


@router.get("/export-excel")
def export_excel(
    start_date: Optional[date] = Query(None, description="Optional start date filter (YYYY-MM-DD)"),
    end_date: Optional[date] = Query(None, description="Optional end date filter (YYYY-MM-DD)"),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Export complete financial history and summary KPI sheet to Excel (.xlsx)."""
    excel_stream = generate_excel_report(db=db, user_id=current_user.id, start_date=start_date, end_date=end_date)
    filename = f"porter_financial_report_{date.today().isoformat()}.xlsx"
    
    headers = {
        "Content-Disposition": f'attachment; filename="{filename}"',
        "Access-Control-Expose-Headers": "Content-Disposition",
    }
    return StreamingResponse(
        excel_stream,
        media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        headers=headers,
    )


@router.get("/export-pdf")
def export_pdf(
    start_date: Optional[date] = Query(None, description="Optional start date filter (YYYY-MM-DD)"),
    end_date: Optional[date] = Query(None, description="Optional end date filter (YYYY-MM-DD)"),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Export clean summary financial report to PDF (.pdf)."""
    pdf_stream = generate_pdf_report(db=db, user_id=current_user.id, start_date=start_date, end_date=end_date)
    filename = f"porter_financial_report_{date.today().isoformat()}.pdf"
    
    headers = {
        "Content-Disposition": f'attachment; filename="{filename}"',
        "Access-Control-Expose-Headers": "Content-Disposition",
    }
    return StreamingResponse(
        pdf_stream,
        media_type="application/pdf",
        headers=headers,
    )
