from datetime import date, datetime
from sqlalchemy import Column, Date, DateTime, Float, ForeignKey, Integer, func
from sqlalchemy.orm import relationship
from app.database.database import Base


class DailySummary(Base):
    __tablename__ = "daily_summary"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    date = Column(Date, default=date.today, nullable=False, index=True)
    total_income = Column(Float, default=0.0, nullable=False)
    total_expense = Column(Float, default=0.0, nullable=False)
    total_emi = Column(Float, default=0.0, nullable=False)
    net_amount = Column(Float, default=0.0, nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)

    # Relationships
    user = relationship("User", back_populates="daily_summaries")

    def __repr__(self) -> str:
        return f"<DailySummary id={self.id} user_id={self.user_id} date={self.date} net={self.net_amount}>"
