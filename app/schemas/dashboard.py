from typing import Optional
from pydantic import BaseModel


class DashboardSummaryResponse(BaseModel):
    # ── Section A: Porter ────────────────────────────────────────────────────
    total_porter:  float = 0.0   # Total Porter earnings
    porter_cash:   float = 0.0   # Cash received from Porter
    porter_online: float = 0.0   # Online received from Porter
    chai_nasto:    float = 0.0   # Riding expense: chai/nasto
    petrol:        float = 0.0   # Riding expense: petrol
    porter_net:    float = 0.0   # total_porter - chai_nasto - petrol

    # ── Section B: Own Shop ───────────────────────────────────────────────────
    paytm:         float = 0.0   # Shop earnings via Paytm
    bharatpay:     float = 0.0   # Shop earnings via BharatPe
    paytm_emi:     float = 0.0   # EMI from Paytm
    bharatpay_emi: float = 0.0   # EMI from BharatPe
    daily_saving:  float = 0.0   # Daily saving from BharatPe
    paytm_net:     float = 0.0   # paytm - paytm_emi
    bharatpay_net: float = 0.0   # bharatpay - bharatpay_emi - daily_saving

    # ── Grand totals ─────────────────────────────────────────────────────────
    total_income:  float = 0.0   # total_porter + paytm + bharatpay
    total_expenses:float = 0.0   # chai_nasto + petrol
    total_emi:     float = 0.0   # paytm_emi + bharatpay_emi
    total_spent:   float = 0.0   # total_expenses + total_emi + daily_saving
    net_earnings:  float = 0.0   # porter_net + paytm_net + bharatpay_net
    net_total:     float = 0.0   # alias for net_earnings

    # ── Legacy compat fields ──────────────────────────────────────────────────
    gpay:          float = 0.0
    bharatpay_old: float = 0.0
    gpay_emi:      float = 0.0
    cash_balance:  float = 0.0
    online_balance:float = 0.0


class DailyDashboardResponse(BaseModel):
    date:          str
    porter_income: float = 0.0
    chai_nasto:    float = 0.0
    petrol:        float = 0.0
    gpay:          float = 0.0
    bharatpay:     float = 0.0
    gpay_emi:      float = 0.0
    bharatpay_emi: float = 0.0
    total_expense: float = 0.0
    total_emi:     float = 0.0
    net_income:    float = 0.0


class MonthlyDashboardResponse(BaseModel):
    month:         int
    year:          int
    total_porter:  float = 0.0
    total_expense: float = 0.0
    total_emi:     float = 0.0
    net_earnings:  float = 0.0
