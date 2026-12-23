from fastapi import HTTPException
from sqlalchemy.orm import Session

from app.modules.users.models.user import User


def error(status: int, code: str, message: str) -> HTTPException:
    return HTTPException(status, {"code": code, "message": message})


def check_verified(claims: dict) -> None:
    if not claims.get("email_verified"):
        raise error(403, "EMAIL_NOT_VERIFIED", "Vui lòng xác thực email")


def check_active(user: User) -> User:
    if not user.status:
        raise error(403, "ACCOUNT_LOCKED", "Tài khoản đã bị khóa")
    return user


def get_me(db: Session, claims: dict) -> User:
    check_verified(claims)
    user = db.get(User, claims["uid"])
    if user is None:
        raise error(404, "USER_NOT_FOUND", "Tài khoản chưa đăng ký")
    return check_active(user)


def register(db: Session, claims: dict, role: str, user_name: str | None) -> User:
    check_verified(claims)
    user = db.get(User, claims["uid"])
    if user is not None:
        return check_active(user)
    user = User(
        uid=claims["uid"],
        email=claims.get("email"),
        user_name=user_name or claims.get("name"),
        role=role,
        status=True,
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    return user