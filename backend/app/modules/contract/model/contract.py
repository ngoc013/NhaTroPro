from datetime import date,datetime
from decimal import Decimal
from sqlalchemy.orm import Mapped, mapped_column
from sqlalchemy import DateTime

from app.core.database import Base
class Contract(Base):
    __tablename__ = "contracts"
    conid : Mapped[str] = mapped_column(primary_key = True)
    rid : Mapped[str]
    tenant_id : Mapped[str]
    content : Mapped[str | None]
    time_start : Mapped[datetime] = mapped_column(DateTime(timezone=True))
    time_end : Mapped[datetime] = mapped_column(DateTime(timezone=True))
    deposit : Mapped[Decimal]
    room_price : Mapped[Decimal]
    status : Mapped[str]
    occupant_count : Mapped[int]
    checkout_date : Mapped[date | None]
    deduction : Mapped[Decimal | None]
    refund_amount : Mapped[Decimal | None]
    checkout_note : Mapped[str | None]
