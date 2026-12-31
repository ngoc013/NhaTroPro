from decimal import Decimal

from sqlalchemy import ForeignKey, Integer, Numeric, String, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base


class Room(Base):
    __tablename__ = "rooms"
    __table_args__ = (
        UniqueConstraint("pid", "room_name", name="uq_rooms_property_room_code"),
    )

    rid: Mapped[str] = mapped_column(String(255), primary_key=True)
    pid: Mapped[str] = mapped_column(
        String(255),
        ForeignKey("properties.pid", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    room_name: Mapped[str] = mapped_column(String(255), nullable=False)
    room_price: Mapped[Decimal] = mapped_column(Numeric(12, 2), nullable=False)
    area: Mapped[Decimal] = mapped_column(Numeric(12, 2), nullable=False)
    max_occupants: Mapped[int] = mapped_column(Integer, nullable=False)
    status: Mapped[str] = mapped_column(String(255), nullable=False, server_default="available")

    ##property = relationship("Property", back_populates="rooms")
    ##contracts = relationship("Contract", back_populates="room")
