from datetime import datetime, timezone
from uuid import uuid4

from fastapi import HTTPException, status
from sqlalchemy import or_, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.core.security import create_access_token, hash_password, verify_password
from app.modules.users.users_model import User
from app.modules.users.users_schemas import (
    ChangePasswordRequest,
    UserCreate,
    UserUpdate,
)


def _normalize_email(email: str | None) -> str | None:
    if email is None:
        return None
    cleaned = email.strip().lower()
    return cleaned or None


def _normalize_sdt(sdt: str | None) -> str | None:
    if sdt is None:
        return None
    cleaned = sdt.strip()
    return cleaned or None


def get_user_by_uid(
    db: Session,
    uid: str,
    *,
    include_deleted: bool = False,
) -> User | None:
    stmt = select(User).where(User.uid == uid)
    if not include_deleted:
        stmt = stmt.where(User.deleted_at.is_(None))
    return db.execute(stmt).scalar_one_or_none()


def get_user_by_identifier(
    db: Session,
    identifier: str,
    *,
    include_deleted: bool = False,
) -> User | None:
    cleaned = identifier.strip()
    lowered = cleaned.lower()

    stmt = select(User).where(
        or_(
            User.email == lowered,
            User.sdt == cleaned,
        )
    )
    if not include_deleted:
        stmt = stmt.where(User.deleted_at.is_(None))
    return db.execute(stmt).scalars().first()


def list_users(
    db: Session,
    *,
    skip: int = 0,
    limit: int = 50,
    role: str | None = None,
    status_filter: bool | None = None,
    include_deleted: bool = False,
) -> list[User]:
    stmt = select(User)
    if not include_deleted:
        stmt = stmt.where(User.deleted_at.is_(None))
    if role is not None:
        stmt = stmt.where(User.role == role)
    if status_filter is not None:
        stmt = stmt.where(User.status == status_filter)

    stmt = stmt.order_by(User.uid).offset(skip).limit(limit)
    return list(db.execute(stmt).scalars().all())


def _ensure_unique_contacts(
    db: Session,
    *,
    email: str | None,
    sdt: str | None,
    exclude_uid: str | None = None,
) -> None:
    if email:
        stmt = select(User.uid).where(
            User.email == email,
            User.deleted_at.is_(None),
        )
        if exclude_uid:
            stmt = stmt.where(User.uid != exclude_uid)
        if db.execute(stmt).first() is not None:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Email đã được sử dụng",
            )

    if sdt:
        stmt = select(User.uid).where(
            User.sdt == sdt,
            User.deleted_at.is_(None),
        )
        if exclude_uid:
            stmt = stmt.where(User.uid != exclude_uid)
        if db.execute(stmt).first() is not None:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Số điện thoại đã được sử dụng",
            )


def create_user(db: Session, payload: UserCreate) -> User:
    email = _normalize_email(payload.email)
    sdt = _normalize_sdt(payload.sdt)

    if not email and not sdt:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="Cần cung cấp email hoặc số điện thoại",
        )

    role = payload.role.strip().lower() if payload.role else "tenant"
    if role not in ("owner", "tenant"):
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="Vai trò chỉ được là owner hoặc tenant",
        )

    _ensure_unique_contacts(db, email=email, sdt=sdt)

    user = User(
        uid=str(uuid4()),
        email=email,
        sdt=sdt,
        user_name=payload.user_name.strip() if payload.user_name else None,
        role=role,
        status=True,
        avatar_url=payload.avatar_url,
        password_hash=hash_password(payload.password),
        token_version=0,
        deleted_at=None,
    )

    db.add(user)
    try:
        db.commit()
    except IntegrityError as exc:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Thông tin người dùng bị trùng hoặc không hợp lệ",
        ) from exc

    db.refresh(user)
    return user


def authenticate_user(db: Session, identifier: str, password: str) -> User:
    user = get_user_by_identifier(db, identifier)
    if not user or not verify_password(password, user.password_hash):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Thông tin đăng nhập không chính xác",
        )

    if user.deleted_at is not None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Tài khoản không còn tồn tại",
        )

    if user.status is False:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Tài khoản đã bị khóa",
        )

    return user


def login_user(db: Session, identifier: str, password: str) -> tuple[str, User]:
    user = authenticate_user(db, identifier, password)
    token = create_access_token(
        data={
            "sub": user.uid,
            "role": user.role,
            "ver": user.token_version,
        }
    )
    return token, user


def update_user(
    db: Session,
    uid: str,
    payload: UserUpdate,
) -> User:
    user = get_user_by_uid(db, uid)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Không tìm thấy người dùng",
        )

    data = payload.model_dump(exclude_unset=True)
    data.pop("role", None)
    data.pop("status", None)

    if "email" in data:
        data["email"] = _normalize_email(data["email"])
    if "sdt" in data:
        data["sdt"] = _normalize_sdt(data["sdt"])
    if "user_name" in data and data["user_name"] is not None:
        data["user_name"] = data["user_name"].strip()

    next_email = data["email"] if "email" in data else user.email
    next_sdt = data["sdt"] if "sdt" in data else user.sdt
    if not next_email and not next_sdt:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="Tài khoản phải có ít nhất email hoặc số điện thoại",
        )

    _ensure_unique_contacts(
        db,
        email=next_email,
        sdt=next_sdt,
        exclude_uid=user.uid,
    )

    for field, value in data.items():
        setattr(user, field, value)

    db.add(user)
    try:
        db.commit()
    except IntegrityError as exc:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Email hoặc số điện thoại đã tồn tại",
        ) from exc

    db.refresh(user)
    return user


def set_user_status(db: Session, uid: str, active: bool) -> User:
    user = get_user_by_uid(db, uid)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Không tìm thấy người dùng",
        )

    if user.deleted_at is not None and active:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Không thể kích hoạt tài khoản đã xóa",
        )

    user.status = active
    if not active:
        user.token_version += 1

    db.add(user)
    db.commit()
    db.refresh(user)
    return user


def change_password(db: Session, uid: str, payload: ChangePasswordRequest) -> User:
    user = get_user_by_uid(db, uid)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Không tìm thấy người dùng",
        )

    if not verify_password(payload.old_password, user.password_hash):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Mật khẩu hiện tại không đúng",
        )

    user.password_hash = hash_password(payload.new_password)
    user.token_version += 1

    db.add(user)
    db.commit()
    db.refresh(user)
    return user


def soft_delete_user(db: Session, uid: str) -> User:
    user = get_user_by_uid(db, uid)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Không tìm thấy người dùng",
        )

    if user.deleted_at is not None:
        return user

    user.deleted_at = datetime.now(timezone.utc)
    user.status = False
    user.token_version += 1

    db.add(user)
    db.commit()
    db.refresh(user)
    return user