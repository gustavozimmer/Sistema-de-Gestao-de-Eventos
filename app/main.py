from fastapi import FastAPI
from app.api.users import user_router
from app.api.auth import auth_router
from app.api.events import event_router

app = FastAPI()

app.include_router(user_router)
app.include_router(auth_router)
app.include_router(event_router)