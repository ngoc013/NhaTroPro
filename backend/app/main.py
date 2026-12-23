from fastapi import FastAPI
from app.modules.users.router.user_router import router as users_router

app = FastAPI(title="NhaTroPro")

app.include_router(users_router)
