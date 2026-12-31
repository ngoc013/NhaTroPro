from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.core.database import Base, engine
from app.modules.properties import properties_model 
from app.modules.users import users_model  
from app.modules.users.users_router import auth, tenants, users_me
from app.modules.contract.router.contract_router import router

Base.metadata.create_all(bind=engine)

app = FastAPI(title="Nhà Trọ Pro API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth)
app.include_router(users_me)
app.include_router(router)
app.include_router(tenants)