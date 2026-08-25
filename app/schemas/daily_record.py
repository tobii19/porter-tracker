import datetime as dt
from typing import List, Optional
from pydantic import BaseModel, Field, ConfigDict


# ─────────────────────────────────────────────────────────────────────────────
# CREATE / INPUT SCHEMA
# ─────────────────────────────────────────────────────────────────────────────
class DailyRecordCreate(BaseModel):
    date: dt.date = Field(default_factory=dt.date.today, description="Date of record (YYYY-MM-DD)")

    # SECTION A — Porter
    total_porter:  float = Field(default=0.0, ge=0, description="Total Porter earnings for the day")
    porter_cash:   float = Field(default=0.0, ge=0, description="Cash received from Porter (part of total_porter)")
    porter_online: float = Field(default=0.0, ge=0, description="Online received from Porter (part of total_porter)")
    chai_nasto:    float = Field(default=0.0, ge=0, description="Riding expense: tea/coffee")
    petrol:        float = Field(default=0.0, ge=0, description="Riding expense: petrol")

    # SECTION B — Own Shop
    paytm:         float = Field(default=0.0, ge=0, description="Shop earnings via Paytm")
    bharatpay:     float = Field(default=0.0, ge=0, description="Shop earnings via BharatPe")
    paytm_emi:     float = Field(default=0.0, ge=0, description="EMI deducted from Paytm earnings")
    bharatpay_emi: float = Field(default=0.0, ge=0, description="EMI deducted from BharatPe earnings")
    daily_saving:  float = Field(default=50.0, ge=0, description="Daily saving deducted from BharatPe (default ₹50)")

    notes: Optional[str] = Field(None, max_length=500, description="Optional daily note")


# ─────────────────────────────────────────────────────────────────────────────
# UPDATE SCHEMA (all fields optional for partial update)
# ─────────────────────────────────────────────────────────────────────────────
class DailyRecordUpdate(BaseModel):
    date: Optional[dt.date] = None

    total_porter:  Optional[float] = Field(None, ge=0)
    porter_cash:   Optional[float] = Field(None, ge=0)
    porter_online: Optional[float] = Field(None, ge=0)
    chai_nasto:    Optional[float] = Field(None, ge=0)
    petrol:        Optional[float] = Field(None, ge=0)

    paytm:         Optional[float] = Field(None, ge=0)
    bharatpay:     Optional[float] = Field(None, ge=0)
    paytm_emi:     Optional[float] = Field(None, ge=0)
    bharatpay_emi: Optional[float] = Field(None, ge=0)
    daily_saving:  Optional[float] = Field(None, ge=0)

    notes: Optional[str] = None


# ─────────────────────────────────────────────────────────────────────────────
# RESPONSE SCHEMA (includes all computed fields)
# ─────────────────────────────────────────────────────────────────────────────
class DailyRecordResponse(BaseModel):
    id:            int
    user_id:       int
    date:          dt.date

    # Section A raw
    total_porter:  float
    porter_cash:   float
    porter_online: float
    chai_nasto:    float
    petrol:        float
    porter_net:    float  # computed: total_porter - chai_nasto - petrol

    # Section B raw
    paytm:         float
    bharatpay:     float
    paytm_emi:     float
    bharatpay_emi: float
    daily_saving:  float
    paytm_net:     float      # computed: paytm - paytm_emi
    bharatpay_net: float      # computed: bharatpay - bharatpay_emi - daily_saving

    # Grand totals
    total_income:   float
    total_expenses: float
    total_emi:      float
    net_total:      float     # porter_net + paytm_net + bharatpay_net

    notes:      Optional[str]
    created_at: dt.datetime
    updated_at: dt.datetime

    model_config = ConfigDict(from_attributes=True)


# ─────────────────────────────────────────────────────────────────────────────
# PAGINATED RESPONSE
# ─────────────────────────────────────────────────────────────────────────────
class PaginatedDailyRecordResponse(BaseModel):
    items:       List[DailyRecordResponse]
    total:       int
    page:        int
    page_size:   int
    total_pages: int
