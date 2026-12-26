from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.modules.properties.properties_router import router as properties_router

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], 
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(properties_router, prefix="/api", tags=["properties"])