from datetime import date, datetime
from sqlalchemy import Column, Date, DateTime, Float, ForeignKey, Integer, String, func
from sqlalchemy.orm import relationship
from app.database.database import Base


class Expense(Base):
    __tablename__ = "expenses"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    category = Column(String(100), nullable=False, index=True)  # chai_nasto, petrol, other, etc.
    amount = Column(Float, nullable=False)
    payment_method = Column(String(100), nullable=False, index=True)  # cash, gpay, bharatpay, porter_cash, porter_online, etc.
    description = Column(String(500), nullable=True)
    date = Column(Date, default=date.today, nullable=False, index=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)

    # Relationships
    user = relationship("User", back_populates="expenses")

    def __repr__(self) -> str:
        return f"<Expense id={self.id} category={self.category} amount={self.amount} method={self.payment_method}>"
