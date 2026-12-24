from datetime import datetime
from decimal import Decimal
from enum import Enum

from sqlalchemy import DateTime, ForeignKey, Numeric, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base


class InvoiceStatus(str, Enum):
    UNPAID = "unpaid"
    PAID = "paid"
    OVERDUE = "overdue"
    CANCELLED = "cancelled"


class Invoice(Base):
    __tablename__ = "invoices"

    inid: Mapped[str] = mapped_column(String(255), primary_key=True)
    conid: Mapped[str] = mapped_column(
        String(255),
        ForeignKey("contracts.conid", ondelete="RESTRICT"),
        nullable=False,
        index=True,
    )
    billing_month: Mapped[str] = mapped_column(String(7), nullable=False, index=True)
    time_finish: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=False), nullable=True
    )
    total_amount: Mapped[Decimal] = mapped_column(Numeric(12, 2), nullable=False)
    status: Mapped[str] = mapped_column(
        String(30),
        nullable=False,
        default=InvoiceStatus.UNPAID.value,
        index=True,
    )

    contract = relationship("Contract", back_populates="invoices")
