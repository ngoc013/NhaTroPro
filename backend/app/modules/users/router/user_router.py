from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.auth import firebase_user
from app.core.database import get_db
from app.modules.users.schemas.user_schema import RegisterIn, UserOut
from app.modules.users.service import user_service

router = APIRouter(tags=["users"])


@router.get("/me", response_model=UserOut)
def me(claims: dict = Depends(firebase_user), db: Session = Depends(get_db)):
    return user_service.get_me(db, claims)


@router.post("/auth/register", response_model=UserOut)
def register(
    body: RegisterIn,
    claims: dict = Depends(firebase_user),
    db: Session = Depends(get_db),
):
    return user_service.register(db, claims, body.role, body.user_name)