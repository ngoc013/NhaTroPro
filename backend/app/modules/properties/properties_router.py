from fastapi import APIRouter, Depends
from sqlalchemy import text
from sqlalchemy.orm import Session

from app.core.database import get_db

router = APIRouter()


@router.get("/properties")
def get_properties(db: Session = Depends(get_db)):
    rows = db.execute(
        text("SELECT pid, pro_name FROM public.properties ORDER BY pid ASC")
    ).mappings().all()
    return [dict(r) for r in rows]