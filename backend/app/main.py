from fastapi import Depends, FastAPI
from sqlalchemy import text
from sqlalchemy.orm import Session

from app.core.database import get_db

app = FastAPI(title="NhaTroPro")

@app.get("/app/v1/rooms")
def health_db(db: Session = Depends(get_db)):
    rows = db.execute(text("SELECT * FROM rooms")).mappings().all()
    return {
        "status": "ok",
        "rooms_count": len(rows),
        "rooms": [dict(r) for r in rows],
    }