from fastapi import APIRouter, Depends, HTTPException, Query, Request, Response, status
from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.database import get_db
from app.core.security import decode_refresh_token, get_current_user
from app.modules.users import users_service
from app.modules.users.users_model import User
from app.modules.users.users_schemas import (
    LoginRequest,
    TenantCreateRequest,
    TokenResponse,
    UserCreate,
    UserOut,
    UserUpdate,
)

auth = APIRouter(prefix="/api/v1/auth", tags=["Auth"])
users_me = APIRouter(prefix="/api/v1/users", tags=["Users me"])
tenants = APIRouter(prefix="/api/v1/tenants", tags=["Tenants"])

REFRESH_COOKIE_NAME = "refresh_token"
REFRESH_COOKIE_PATH = "/api/v1/auth"


def _set_refresh_cookie(response: Response, token: str) -> None:
    response.set_cookie(
        key=REFRESH_COOKIE_NAME,
        value=token,
        httponly=True,
        secure=settings.COOKIE_SECURE,
        samesite=settings.COOKIE_SAMESITE,
        max_age=settings.REFRESH_TOKEN_EXPIRE_DAYS * 24 * 60 * 60,
        path=REFRESH_COOKIE_PATH,
    )


def _clear_refresh_cookie(response: Response) -> None:
    response.delete_cookie(
        key=REFRESH_COOKIE_NAME,
        httponly=True,
        secure=settings.COOKIE_SECURE,
        samesite=settings.COOKIE_SAMESITE,
        path=REFRESH_COOKIE_PATH,
    )


def _require_owner(current_user: User) -> None:
    if current_user.role != "owner":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Không có quyền truy cập",
        )


@auth.post("/register", response_model=TokenResponse, status_code=status.HTTP_201_CREATED)
def register(
    payload: TenantCreateRequest,
    response: Response,
    db: Session = Depends(get_db),
) -> TokenResponse:
    user_payload = UserCreate(**payload.model_dump(), role="tenant")
    user = users_service.create_user(db, user_payload)
    if user.status is False:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Tài khoản đã bị khóa",
        )
    access_token, refresh_token = users_service.issue_token_pair(user)
    _set_refresh_cookie(response, refresh_token)
    return TokenResponse(access_token=access_token, user=user)


@auth.post("/login", response_model=TokenResponse)
def login(
    payload: LoginRequest,
    response: Response,
    db: Session = Depends(get_db),
) -> TokenResponse:
    user = users_service.authenticate_user(db, payload.identifier, payload.password)
    access_token, refresh_token = users_service.issue_token_pair(user)
    _set_refresh_cookie(response, refresh_token)
    return TokenResponse(access_token=access_token, user=user)


@auth.post("/refresh", response_model=TokenResponse)
def refresh(
    request: Request,
    response: Response,
    db: Session = Depends(get_db),
) -> TokenResponse:
    raw_refresh = request.cookies.get(REFRESH_COOKIE_NAME)
    if not raw_refresh:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Thiếu refresh token",
        )

    payload = decode_refresh_token(raw_refresh)
    user_id = payload.get("sub")
    token_ver = payload.get("ver")
    if not user_id or token_ver is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Refresh token thiếu sub hoặc ver",
        )

    user = users_service.get_user_by_uid(db, str(user_id))
    if not user or user.token_version != token_ver:
        _clear_refresh_cookie(response)
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Refresh token đã bị thu hồi",
        )

    if user.status is False:
        _clear_refresh_cookie(response)
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Tài khoản đã bị vô hiệu hóa",
        )

    access_token = users_service.issue_access_token(user)
    return TokenResponse(access_token=access_token, user=user)


@auth.post("/logout")
def logout(response: Response) -> dict[str, str]:
    _clear_refresh_cookie(response)
    return {"detail": "Đã đăng xuất"}


@auth.post("/logout-all")
def logout_all(
    response: Response,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> dict[str, str]:
    users_service.revoke_all_sessions(db, current_user.uid)
    _clear_refresh_cookie(response)
    return {"detail": "Đã đăng xuất khỏi mọi thiết bị"}


@users_me.get("/me", response_model=UserOut)
def get_me(current_user: User = Depends(get_current_user)) -> User:
    return current_user


@users_me.patch("/me", response_model=UserOut)
def update_me(
    payload: UserUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> User:
    return users_service.update_user(db, current_user.uid, payload)


@users_me.delete("/me", response_model=UserOut)
def delete_me(
    response: Response,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> User:
    deleted = users_service.soft_delete_user(db, current_user.uid)
    _clear_refresh_cookie(response)
    return deleted


@tenants.get("", response_model=list[UserOut])
def list_tenants(
    skip: int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=200),
    status_filter: bool | None = Query(None),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> list[User]:
    _require_owner(current_user)
    return users_service.list_users(
        db,
        skip=skip,
        limit=limit,
        role="tenant",
        status_filter=status_filter,
    )


@tenants.post("", response_model=UserOut, status_code=status.HTTP_201_CREATED)
def create_tenant(
    payload: TenantCreateRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> User:
    _require_owner(current_user)
    user_payload = UserCreate(**payload.model_dump(), role="tenant")
    return users_service.create_user(db, user_payload)


@tenants.get("/{tenant_id}", response_model=UserOut)
def get_tenant(
    tenant_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> User:
    _require_owner(current_user)
    user = users_service.get_user_by_uid(db, tenant_id)
    if not user or user.role != "tenant":
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Không tìm thấy khách thuê",
        )
    return user


@tenants.patch("/{tenant_id}", response_model=UserOut)
def update_tenant(
    tenant_id: str,
    payload: UserUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> User:
    _require_owner(current_user)
    existing = users_service.get_user_by_uid(db, tenant_id)
    if not existing or existing.role != "tenant":
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Không tìm thấy khách thuê",
        )
    return users_service.update_user(db, tenant_id, payload)
