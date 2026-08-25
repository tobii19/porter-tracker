import datetime as dt
from typing import List, Optional
from pydantic import BaseModel, Field, ConfigDict


class EMIBase(BaseModel):
    platform: str = Field(..., description="EMI Platform (e.g. gpay, bharatpay, other)")
    amount: float = Field(..., gt=0, description="EMI amount (must be positive)")
    description: Optional[str] = Field(None, max_length=500, description="EMI payment note")
    date: dt.date = Field(default_factory=dt.date.today, description="Date of EMI payment (YYYY-MM-DD)")


class EMICreate(EMIBase):
    pass


class EMIUpdate(BaseModel):
    platform: Optional[str] = None
    amount: Optional[float] = Field(None, gt=0)
    description: Optional[str] = None
    date: Optional[dt.date] = None


class EMIResponse(EMIBase):
    id: int
    user_id: int
    created_at: dt.datetime

    model_config = ConfigDict(from_attributes=True)


class PaginatedEMIResponse(BaseModel):
    items: List[EMIResponse]
    total: int
    page: int
    page_size: int
    total_pages: int
