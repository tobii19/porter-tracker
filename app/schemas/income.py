import datetime as dt
from typing import List, Optional
from pydantic import BaseModel, Field, ConfigDict


class IncomeBase(BaseModel):
    amount: float = Field(..., gt=0, description="Income amount (must be positive)")
    source: str = Field(default="porter", description="Source of income, e.g., 'porter'")
    description: Optional[str] = Field(None, max_length=500, description="Optional notes or trip details")
    date: dt.date = Field(default_factory=dt.date.today, description="Date of earnings (YYYY-MM-DD)")


class IncomeCreate(IncomeBase):
    pass


class IncomeUpdate(BaseModel):
    amount: Optional[float] = Field(None, gt=0)
    source: Optional[str] = None
    description: Optional[str] = None
    date: Optional[dt.date] = None


class IncomeResponse(IncomeBase):
    id: int
    user_id: int
    created_at: dt.datetime

    model_config = ConfigDict(from_attributes=True)


class PaginatedIncomeResponse(BaseModel):
    items: List[IncomeResponse]
    total: int
    page: int
    page_size: int
    total_pages: int
