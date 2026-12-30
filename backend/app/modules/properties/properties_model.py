from sqlalchemy import ForeignKey, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base


class Property(Base):
    __tablename__ = "properties"

    pid: Mapped[str] = mapped_column(String(255), primary_key=True)
    owner_id: Mapped[str] = mapped_column(
        String(255),
        ForeignKey("users.uid", ondelete="RESTRICT"),
        nullable=False,
        index=True,
    )
    pro_name: Mapped[str] = mapped_column(String(255), nullable=False)
    address: Mapped[str] = mapped_column(String(255), nullable=False)

    ##owner = relationship("User", back_populates="properties")
    ##rooms = relationship("Room", back_populates="property", cascade="all, delete-orphan")
