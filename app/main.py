from fastapi import FastAPI

from app.auth.routes import auth_router
from app.users.routes import users_router

app = FastAPI(title="AI Chat API")
app.include_router(auth_router)
app.include_router(users_router)
