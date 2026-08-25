import datetime as dt
from typing import List, Optional
from pydantic import BaseModel, Field, ConfigDict


class ExpenseBase(BaseModel):
    category: str = Field(..., description="Expense category (e.g. chai_nasto, petrol, other, gpay, bharatpay)")
    amount: float = Field(..., gt=0, description="Expense amount (must be positive)")
    payment_method: str = Field(..., description="Payment method (e.g. cash, gpay, bharatpay, porter_cash, porter_online)")
    description: Optional[str] = Field(None, max_length=500, description="Expense description or note")
    date: dt.date = Field(default_factory=dt.date.today, description="Date of expense (YYYY-MM-DD)")


class ExpenseCreate(ExpenseBase):
    pass


class ExpenseUpdate(BaseModel):
    category: Optional[str] = None
    amount: Optional[float] = Field(None, gt=0)
    payment_method: Optional[str] = None
    description: Optional[str] = None
    date: Optional[dt.date] = None


class ExpenseResponse(ExpenseBase):
    id: int
    user_id: int
    created_at: dt.datetime

    model_config = ConfigDict(from_attributes=True)


class PaginatedExpenseResponse(BaseModel):
    items: List[ExpenseResponse]
    total: int
    page: int
    page_size: int
    total_pages: int
