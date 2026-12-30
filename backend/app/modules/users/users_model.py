from datetime import datetime

from sqlalchemy import Boolean, CheckConstraint, DateTime, Index, Integer, String, text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base


class User(Base):
    __tablename__ = "users"
    __table_args__ = (
        CheckConstraint("role IN ('owner', 'tenant')", name="chk_users_role"),
        CheckConstraint("email IS NOT NULL OR sdt IS NOT NULL", name="chk_users_email_or_sdt"),
        Index(
            "uq_users_email_active",
            "email",
            unique=True,
            postgresql_where=text("deleted_at IS NULL"),
        ),
        Index(
            "uq_users_sdt_active",
            "sdt",
            unique=True,
            postgresql_where=text("deleted_at IS NULL"),
        ),
        Index(
            "uq_users_username_active",
            "user_name",
            unique=True,
            postgresql_where=text("deleted_at IS NULL"),
        ),
    )

    uid: Mapped[str] = mapped_column(String(255), primary_key=True)
    sdt: Mapped[str | None] = mapped_column(String(255), nullable=True)
    email: Mapped[str | None] = mapped_column(String(255), nullable=True)
    user_name: Mapped[str | None] = mapped_column(String(255), nullable=True)
    role: Mapped[str] = mapped_column(
        String(20),
        nullable=False,
        server_default=text("'tenant'"),
    )
    status: Mapped[bool] = mapped_column(Boolean, nullable=False, server_default=text("true"))
    avatar_url: Mapped[str | None] = mapped_column(String(500), nullable=True)
    deleted_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    password_hash: Mapped[str] = mapped_column(String(255), nullable=False)
    token_version: Mapped[int] = mapped_column(Integer, nullable=False, server_default=text("0"))

   ## properties = relationship("Property", back_populates="owner")
   ## contracts = relationship("Contract", back_populates="tenant")