from datetime import datetime
from decimal import Decimal
from enum import Enum

from sqlalchemy import DateTime, ForeignKey, Numeric, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base


class ContractStatus(str, Enum):
    DRAFT = "draft"
    ACTIVE = "active"
    EXPIRED = "expired"
    TERMINATED = "terminated"


class Contract(Base):
    __tablename__ = "contracts"

    conid: Mapped[str] = mapped_column(String(255), primary_key=True)
    rid: Mapped[str] = mapped_column(
        String(255),
        ForeignKey("rooms.rid", ondelete="RESTRICT"),
        nullable=False,
        index=True,
    )
    tenant_id: Mapped[str] = mapped_column(
        String(255),
        ForeignKey("users.uid", ondelete="RESTRICT"),
        nullable=False,
        index=True,
    )
    content: Mapped[str | None] = mapped_column(Text, nullable=True)
    time_start: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    time_end: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    deposit: Mapped[Decimal | None] = mapped_column(
        Numeric(12, 2), nullable=True, default=Decimal("0.00")
    )
    room_price: Mapped[Decimal] = mapped_column(Numeric(12, 2), nullable=False)
    status: Mapped[str] = mapped_column(
        String(30),
        nullable=False,
        default=ContractStatus.DRAFT.value,
        index=True,
    )

    room = relationship("Room", back_populates="contracts")
    tenant = relationship("User", back_populates="contracts")
    invoices = relationship("Invoice", back_populates="contract")
