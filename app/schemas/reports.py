from datetime import date
from typing import Dict, Optional, List
from pydantic import BaseModel


class CategoryReportResponse(BaseModel):
    chai_nasto: float = 0.0
    petrol: float = 0.0
    other: float = 0.0
    gpay: float = 0.0
    bharatpay: float = 0.0
    categories: Dict[str, float] = {}


class IncomeExpenseReportResponse(BaseModel):
    income: float = 0.0
    expense: float = 0.0
    emi: float = 0.0
    net: float = 0.0


class PaymentMethodReportResponse(BaseModel):
    cash: float = 0.0
    gpay: float = 0.0
    bharatpay: float = 0.0
    porter_cash: float = 0.0
    porter_online: float = 0.0
    payment_methods: Dict[str, float] = {}


class DateRangeReportResponse(BaseModel):
    start_date: str
    end_date: str
    total_income: float = 0.0
    total_expense: float = 0.0
    total_emi: float = 0.0
    net_earnings: float = 0.0
    expenses_by_category: Dict[str, float] = {}
    expenses_by_payment_method: Dict[str, float] = {}
