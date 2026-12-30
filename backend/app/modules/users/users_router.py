from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.security import get_current_user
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


def _require_owner(current_user: User) -> None:
    if current_user.role != "owner":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Không có quyền truy cập",
        )


@auth.post("/register", response_model=TokenResponse, status_code=status.HTTP_201_CREATED)
def register(payload: TenantCreateRequest, db: Session = Depends(get_db)) -> TokenResponse:
    user_payload = UserCreate(**payload.model_dump(), role="tenant")
    user = users_service.create_user(db, user_payload)
    token, user = users_service.login_user(
        db,
        user.email or user.sdt,
        payload.password,
    )
    return TokenResponse(access_token=token, user=user)


@auth.post("/login", response_model=TokenResponse)
def login(payload: LoginRequest, db: Session = Depends(get_db)) -> TokenResponse:
    token, user = users_service.login_user(db, payload.identifier, payload.password)
    return TokenResponse(access_token=token, user=user)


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
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> User:
    return users_service.soft_delete_user(db, current_user.uid)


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