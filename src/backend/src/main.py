from fastapi import FastAPI
from .database import database
from .models import user_model
from .router import router as auth_router
from fastapi.middleware.cors import CORSMiddleware

user_model.Base.metadata.create_all(bind=database.engine)

app = FastAPI(title="Auth API", version="1.0")

origins = ["*"]

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"], 
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth_router)
