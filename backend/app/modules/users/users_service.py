from datetime import datetime, timezone
from uuid import uuid4

from fastapi import HTTPException, status
from passlib.exc import UnknownHashError
from sqlalchemy import or_, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.core.security import (
    create_access_token,
    create_refresh_token,
    hash_password,
    verify_password,
)
from app.modules.users.users_model import User
from app.modules.users.users_schemas import (
    ChangePasswordRequest,
    UserCreate,
    UserUpdate,
)

ALLOWED_ROLES = ("owner", "tenant")


def _normalize(value: str | None, *, lower: bool = False) -> str | None:
    if value is None:
        return None
    cleaned = value.strip().lower() if lower else value.strip()
    return cleaned or None


def _safe_verify_password(plain_password: str, hashed_password: str) -> bool:
    try:
        return verify_password(plain_password, hashed_password)
    except UnknownHashError:
        return False


def _commit_user(db: Session, user: User, error_detail: str) -> User:
    db.add(user)
    try:
        db.commit()
    except IntegrityError as exc:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=error_detail,
        ) from exc
    db.refresh(user)
    return user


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


def _get_user_or_404(
    db: Session,
    uid: str,
    *,
    include_deleted: bool = False,
) -> User:
    user = get_user_by_uid(db, uid, include_deleted=include_deleted)
    if user is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Không tìm thấy người dùng",
        )
    return user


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


def _ensure_unique_user_fields(
    db: Session,
    *,
    email: str | None,
    sdt: str | None,
    user_name: str | None,
    exclude_uid: str | None = None,
) -> None:
    checks = (
        (User.email, email, "Email đã được sử dụng"),
        (User.sdt, sdt, "Số điện thoại đã được sử dụng"),
        (User.user_name, user_name, "Tên người dùng đã được sử dụng"),
    )
    for column, value, detail in checks:
        if not value:
            continue
        stmt = select(User.uid).where(
            column == value,
            User.deleted_at.is_(None),
        )
        if exclude_uid:
            stmt = stmt.where(User.uid != exclude_uid)
        if db.execute(stmt).first() is not None:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail=detail,
            )


def _ensure_contact_exists(email: str | None, sdt: str | None, detail: str) -> None:
    if not email and not sdt:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=detail,
        )


def create_user(db: Session, payload: UserCreate) -> User:
    email = _normalize(payload.email, lower=True)
    sdt = _normalize(payload.sdt)
    user_name = _normalize(payload.user_name)
    _ensure_contact_exists(email, sdt, "Cần cung cấp email hoặc số điện thoại")

    role = payload.role.strip().lower() if payload.role else "tenant"
    if role not in ALLOWED_ROLES:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="Vai trò chỉ được là owner hoặc tenant",
        )

    _ensure_unique_user_fields(
        db,
        email=email,
        sdt=sdt,
        user_name=user_name,
    )

    user = User(
        uid=str(uuid4()),
        email=email,
        sdt=sdt,
        user_name=user_name,
        role=role,
        status=True,
        avatar_url=payload.avatar_url,
        password_hash=hash_password(payload.password),
        token_version=0,
        deleted_at=None,
    )

    return _commit_user(db, user, "Thông tin người dùng bị trùng hoặc không hợp lệ")


def authenticate_user(db: Session, identifier: str, password: str) -> User:
    user = get_user_by_identifier(db, identifier)
    if not user or not _safe_verify_password(password, user.password_hash):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Thông tin đăng nhập không chính xác",
        )

    if user.status is False:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Tài khoản đã bị khóa",
        )

    return user


def issue_access_token(user: User) -> str:
    return create_access_token(
        subject=user.uid,
        role=user.role,
        token_version=user.token_version,
    )


def issue_token_pair(user: User) -> tuple[str, str]:
    access_token = issue_access_token(user)
    refresh_token = create_refresh_token(
        subject=user.uid,
        token_version=user.token_version,
    )
    return access_token, refresh_token


def login_user(db: Session, identifier: str, password: str) -> tuple[str, str, User]:
    user = authenticate_user(db, identifier, password)
    access_token, refresh_token = issue_token_pair(user)
    return access_token, refresh_token, user


def revoke_all_sessions(db: Session, uid: str) -> User:
    user = _get_user_or_404(db, uid)
    user.token_version += 1
    return _commit_user(db, user, "Không thể thu hồi phiên đăng nhập")


def update_user(
    db: Session,
    uid: str,
    payload: UserUpdate,
) -> User:
    user = _get_user_or_404(db, uid)
    data = payload.model_dump(exclude_unset=True)

    for field in ("email", "sdt", "user_name"):
        if field in data:
            data[field] = _normalize(data[field], lower=field == "email")

    next_email = data["email"] if "email" in data else user.email
    next_sdt = data["sdt"] if "sdt" in data else user.sdt
    next_user_name = data["user_name"] if "user_name" in data else user.user_name
    _ensure_contact_exists(
        next_email,
        next_sdt,
        "Tài khoản phải có ít nhất email hoặc số điện thoại",
    )

    _ensure_unique_user_fields(
        db,
        email=next_email,
        sdt=next_sdt,
        user_name=next_user_name,
        exclude_uid=user.uid,
    )

    for field, value in data.items():
        setattr(user, field, value)

    return _commit_user(db, user, "Thông tin người dùng bị trùng hoặc không hợp lệ")


def set_user_status(db: Session, uid: str, status_value: bool) -> User:
    user = _get_user_or_404(db, uid, include_deleted=True)
    if user.deleted_at is not None and status_value:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Không thể kích hoạt tài khoản đã xóa",
        )

    if user.status == status_value:
        return user

    user.status = status_value
    if not status_value:
        user.token_version += 1

    return _commit_user(db, user, "Không thể cập nhật trạng thái người dùng")


def change_password(db: Session, uid: str, payload: ChangePasswordRequest) -> User:
    user = _get_user_or_404(db, uid)
    if not _safe_verify_password(payload.old_password, user.password_hash):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Mật khẩu hiện tại không đúng",
        )

    user.password_hash = hash_password(payload.new_password)
    user.token_version += 1
    return _commit_user(db, user, "Không thể đổi mật khẩu")


def soft_delete_user(db: Session, uid: str) -> User:
    user = _get_user_or_404(db, uid, include_deleted=True)
    if user.deleted_at is not None:
        return user

    user.deleted_at = datetime.now(timezone.utc)
    user.status = False
    user.token_version += 1
    return _commit_user(db, user, "Không thể xóa người dùng")