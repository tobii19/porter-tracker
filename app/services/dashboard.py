"""
Dashboard aggregation service.

Business logic:
  Porter net  = total_porter - chai_nasto - petrol
  Paytm net   = paytm - paytm_emi
  BharatPe net= bharatpay - bharatpay_emi - daily_saving
  Net total   = porter_net + paytm_net + bharatpay_net
"""
from datetime import date
from typing import Optional
from sqlalchemy import func, case, extract
from sqlalchemy.orm import Session

from app.models.income import Income
from app.models.expense import Expense
from app.models.emi import EMIPayment
from app.models.daily_record import DailyRecord
from app.schemas.dashboard import (
    DashboardSummaryResponse,
    DailyDashboardResponse,
    MonthlyDashboardResponse,
)


def _sum(db, col, *filters):
    """Helper: SUM with optional filters, returns float."""
    q = db.query(func.coalesce(func.sum(col), 0.0))
    for f in filters:
        q = q.filter(f)
    return float(q.scalar() or 0.0)


def get_dashboard_summary(
    db: Session,
    user_id: int,
    start_date: Optional[date] = None,
    end_date:   Optional[date] = None,
) -> DashboardSummaryResponse:
    """
    Aggregate financial totals from the DailyRecord all-in-one table.
    Legacy Income / Expense / EMI tables are also summed for backward compatibility.
    """
    # ─── Date filters ────────────────────────────────────────────────────────
    def rec_f(col): return [DailyRecord.user_id == user_id] + (
        [DailyRecord.date >= start_date] if start_date else []) + (
        [DailyRecord.date <= end_date]   if end_date   else [])

    # ─── SECTION A: Porter ───────────────────────────────────────────────────
    total_porter  = _sum(db, DailyRecord.total_porter,  *rec_f(None))
    porter_cash   = _sum(db, DailyRecord.porter_cash,   *rec_f(None))
    porter_online = _sum(db, DailyRecord.porter_online, *rec_f(None))
    chai_nasto    = _sum(db, DailyRecord.chai_nasto,    *rec_f(None))
    petrol        = _sum(db, DailyRecord.petrol,        *rec_f(None))
    porter_net    = _sum(db, DailyRecord.porter_net,    *rec_f(None))

    # ─── SECTION B: Own Shop ─────────────────────────────────────────────────
    paytm         = _sum(db, DailyRecord.paytm,         *rec_f(None))
    bharatpay     = _sum(db, DailyRecord.bharatpay,     *rec_f(None))
    paytm_emi     = _sum(db, DailyRecord.paytm_emi,     *rec_f(None))
    bharatpay_emi = _sum(db, DailyRecord.bharatpay_emi, *rec_f(None))
    daily_saving  = _sum(db, DailyRecord.daily_saving,  *rec_f(None))
    paytm_net     = _sum(db, DailyRecord.paytm_net,     *rec_f(None))
    bharatpay_net = _sum(db, DailyRecord.bharatpay_net, *rec_f(None))

    # ─── Grand totals ────────────────────────────────────────────────────────
    total_income  = _sum(db, DailyRecord.total_income,  *rec_f(None))
    total_expenses= _sum(db, DailyRecord.total_expenses,*rec_f(None))
    total_emi     = _sum(db, DailyRecord.total_emi,     *rec_f(None))
    net_total     = _sum(db, DailyRecord.net_total,     *rec_f(None))

    # ─── Legacy individual tables (backward compat) ──────────────────────────
    def inc_f():
        fs = [Income.user_id == user_id]
        if start_date: fs.append(Income.date >= start_date)
        if end_date:   fs.append(Income.date <= end_date)
        return fs

    def exp_f():
        fs = [Expense.user_id == user_id]
        if start_date: fs.append(Expense.date >= start_date)
        if end_date:   fs.append(Expense.date <= end_date)
        return fs

    def emi_f():
        fs = [EMIPayment.user_id == user_id]
        if start_date: fs.append(EMIPayment.date >= start_date)
        if end_date:   fs.append(EMIPayment.date <= end_date)
        return fs

    leg_porter   = _sum(db, Income.amount, *inc_f())
    leg_expenses = _sum(db, Expense.amount, *exp_f())
    leg_emi      = _sum(db, EMIPayment.amount, *emi_f())

    leg_chai = _sum(db, Expense.amount, *(exp_f() + [Expense.category == "chai_nasto"]))
    leg_petrol = _sum(db, Expense.amount, *(exp_f() + [Expense.category == "petrol"]))
    leg_gpay = _sum(db, Expense.amount, *(exp_f() + [Expense.category == "gpay"]))
    leg_bharatpay = _sum(db, Expense.amount, *(exp_f() + [Expense.category == "bharatpay"]))

    leg_gpay_emi = _sum(db, EMIPayment.amount, *(emi_f() + [EMIPayment.platform == "gpay"]))
    leg_bharatpay_emi = _sum(db, EMIPayment.amount, *(emi_f() + [EMIPayment.platform == "bharatpay"]))

    chai_nasto    += leg_chai
    petrol        += leg_petrol
    paytm         += leg_gpay
    bharatpay     += leg_bharatpay
    paytm_emi     += leg_gpay_emi
    bharatpay_emi += leg_bharatpay_emi

    # Merge legacy + new records
    total_porter  += leg_porter
    total_income  += leg_porter
    total_expenses+= leg_expenses
    total_emi     += leg_emi
    net_total     += leg_porter - leg_expenses - leg_emi

    return DashboardSummaryResponse(
        # Porter section
        total_porter  = total_porter,
        porter_cash   = porter_cash,
        porter_online = porter_online,
        chai_nasto    = chai_nasto,
        petrol        = petrol,
        porter_net    = porter_net,

        # Shop section
        paytm         = paytm,
        bharatpay     = bharatpay,
        paytm_emi     = paytm_emi,
        bharatpay_emi = bharatpay_emi,
        daily_saving  = daily_saving,
        paytm_net     = paytm_net,
        bharatpay_net = bharatpay_net,

        # Grand totals
        total_income  = total_income,
        total_expenses= total_expenses,
        total_emi     = total_emi,
        net_earnings  = net_total,

        # Legacy compat
        gpay          = paytm,
        bharatpay_old = bharatpay,
        gpay_emi      = paytm_emi,
        cash_balance  = porter_cash,
        online_balance= porter_online,
        total_spent   = total_expenses + total_emi,
        net_total     = net_total,
    )


def get_daily_dashboard(
    db: Session,
    user_id: int,
    target_date: date,
) -> DailyDashboardResponse:
    summary = get_dashboard_summary(db, user_id, start_date=target_date, end_date=target_date)
    return DailyDashboardResponse(
        date          = target_date.isoformat(),
        porter_income = summary.total_porter,
        chai_nasto    = summary.chai_nasto,
        petrol        = summary.petrol,
        gpay          = summary.paytm,
        bharatpay     = summary.bharatpay,
        gpay_emi      = summary.paytm_emi,
        bharatpay_emi = summary.bharatpay_emi,
        total_expense = summary.total_expenses,
        total_emi     = summary.total_emi,
        net_income    = summary.net_total,
    )


def get_monthly_dashboard(
    db: Session,
    user_id: int,
    month: int,
    year: int,
) -> MonthlyDashboardResponse:
    def mf(col, model):
        return (
            db.query(func.coalesce(func.sum(col), 0.0))
            .filter(model.user_id == user_id, extract("month", model.date) == month, extract("year", model.date) == year)
            .scalar() or 0.0
        )

    total_porter  = float(mf(DailyRecord.total_porter,   DailyRecord))
    paytm         = float(mf(DailyRecord.paytm,          DailyRecord))
    bharatpay     = float(mf(DailyRecord.bharatpay,      DailyRecord))
    total_expense = float(mf(DailyRecord.total_expenses, DailyRecord))
    total_emi     = float(mf(DailyRecord.total_emi,      DailyRecord))
    net_total     = float(mf(DailyRecord.net_total,      DailyRecord))

    leg_porter    = float(mf(Income.amount,      Income))
    leg_expense   = float(mf(Expense.amount,     Expense))
    leg_emi       = float(mf(EMIPayment.amount,  EMIPayment))

    return MonthlyDashboardResponse(
        month        = month,
        year         = year,
        total_porter = total_porter + leg_porter,
        total_expense= total_expense + leg_expense,
        total_emi    = total_emi + leg_emi,
        net_earnings = net_total + (leg_porter - leg_expense - leg_emi),
    )
