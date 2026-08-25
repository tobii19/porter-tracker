from datetime import date
from sqlalchemy import Column, Date, DateTime, Float, ForeignKey, Integer, String, func
from sqlalchemy.orm import relationship
from app.database.database import Base


class DailyRecord(Base):
    """
    Single all-in-one daily financial record.

    SECTIONS:
    ─────────
    A) PORTER SECTION (Delivery job income & riding expenses)
       total_porter  = Total Porter earnings for the day
       porter_cash   = Cash received from Porter  ┐ porter_cash + porter_online
       porter_online = Online received from Porter ┘  must equal total_porter
       chai_nasto    = Tea/coffee expense while riding (deducted from Porter)
       petrol        = Petrol expense (deducted from Porter)
       porter_net    = total_porter - chai_nasto - petrol  (computed)

    B) OWN SHOP SECTION (General shop earnings)
       paytm         = Shop earnings via Paytm
       bharatpay     = Shop earnings via BharatPe
       paytm_emi     = EMI deducted from Paytm earnings
       bharatpay_emi = EMI deducted from BharatPe earnings
       daily_saving  = Fixed daily saving from BharatPe (default ₹50, editable)
       paytm_net     = paytm - paytm_emi  (computed)
       bharatpay_net = bharatpay - bharatpay_emi - daily_saving  (computed)

    C) GRAND TOTAL
       net_total     = porter_net + paytm_net + bharatpay_net  (computed)
    """
    __tablename__ = "daily_records"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    date = Column(Date, default=date.today, nullable=False, index=True)

    # ── SECTION A: PORTER ────────────────────────────────────────────────────
    total_porter  = Column(Float, default=0.0, nullable=False)   # Total Porter daily earnings
    porter_cash   = Column(Float, default=0.0, nullable=False)   # Cash component of Porter pay
    porter_online = Column(Float, default=0.0, nullable=False)   # Online component of Porter pay
    chai_nasto    = Column(Float, default=0.0, nullable=False)   # Riding expense: tea/coffee
    petrol        = Column(Float, default=0.0, nullable=False)   # Riding expense: petrol

    # Computed: Porter net after riding expenses
    porter_net    = Column(Float, default=0.0, nullable=False)

    # ── SECTION B: OWN SHOP ──────────────────────────────────────────────────
    paytm         = Column(Float, default=0.0, nullable=False)   # Shop earnings via Paytm
    bharatpay     = Column(Float, default=0.0, nullable=False)   # Shop earnings via BharatPe
    paytm_emi     = Column(Float, default=0.0, nullable=False)   # EMI from Paytm earnings
    bharatpay_emi = Column(Float, default=0.0, nullable=False)   # EMI from BharatPe earnings
    daily_saving  = Column(Float, default=50.0, nullable=False)  # Daily saving (default ₹50)

    # Computed: Shop nets
    paytm_net     = Column(Float, default=0.0, nullable=False)   # paytm - paytm_emi
    bharatpay_net = Column(Float, default=0.0, nullable=False)   # bharatpay - bharatpay_emi - daily_saving

    # ── SECTION C: GRAND TOTALS ───────────────────────────────────────────────
    total_income  = Column(Float, default=0.0, nullable=False)   # total_porter + paytm + bharatpay
    total_expenses= Column(Float, default=0.0, nullable=False)   # chai_nasto + petrol
    total_emi     = Column(Float, default=0.0, nullable=False)   # paytm_emi + bharatpay_emi
    net_total     = Column(Float, default=0.0, nullable=False)   # porter_net + paytm_net + bharatpay_net

    notes = Column(String(500), nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False)

    # Relationship
    user = relationship("User", back_populates="daily_records")

    def calculate_totals(self):
        """
        Recompute all derived financial fields from raw inputs.

        PORTER NET = total_porter - chai_nasto - petrol
        PAYTM NET  = paytm - paytm_emi
        BHARATPE NET = bharatpay - bharatpay_emi - daily_saving
        NET TOTAL  = porter_net + paytm_net + bharatpay_net
        """
        p   = float(self.total_porter  or 0.0)
        pc  = float(self.porter_cash   or 0.0)
        po  = float(self.porter_online or 0.0)
        cn  = float(self.chai_nasto    or 0.0)
        pet = float(self.petrol        or 0.0)

        ptm = float(self.paytm         or 0.0)
        bp  = float(self.bharatpay     or 0.0)
        pe  = float(self.paytm_emi     or 0.0)
        be  = float(self.bharatpay_emi or 0.0)
        ds  = float(self.daily_saving  if self.daily_saving is not None else 50.0)

        # Section A
        self.porter_net    = p - cn - pet

        # Section B
        self.paytm_net     = ptm - pe
        self.bharatpay_net = bp - be - ds

        # Grand totals
        self.total_income  = p + ptm + bp
        self.total_expenses= cn + pet
        self.total_emi     = pe + be
        self.net_total     = self.porter_net + self.paytm_net + self.bharatpay_net
