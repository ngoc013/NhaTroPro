import firebase_admin
from fastapi import Depends, HTTPException
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from firebase_admin import auth, credentials
from app.core.config import settings

firebase_admin.initialize_app(
    credentials.Certificate(settings.firebase_credentials))
bearer = HTTPBearer()

def firebase_user(cred: HTTPAuthorizationCredentials = Depends(bearer)):
    try:
        return auth.verify_id_token(cred.credentials)
    except Exception:
        raise HTTPException(401, {"code": "INVALID_TOKEN",
                                  "message": "Phiên đăng nhập không hợp lệ"})