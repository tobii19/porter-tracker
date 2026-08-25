from datetime import date, datetime
from sqlalchemy import Column, Date, DateTime, Float, ForeignKey, Integer, String, func
from sqlalchemy.orm import relationship
from app.database.database import Base


class EMIPayment(Base):
    __tablename__ = "emi_payments"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    platform = Column(String(100), nullable=False, index=True)  # gpay, bharatpay, etc.
    amount = Column(Float, nullable=False)
    description = Column(String(500), nullable=True)
    date = Column(Date, default=date.today, nullable=False, index=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)

    # Relationships
    user = relationship("User", back_populates="emi_payments")

    def __repr__(self) -> str:
        return f"<EMIPayment id={self.id} platform={self.platform} amount={self.amount} date={self.date}>"
