from fastapi import FastAPI

from app.routers import auth_router, health_router, workspaces_router

app = FastAPI(title="TabFlow API", version="0.1.0")

app.include_router(health_router)
app.include_router(auth_router)
app.include_router(workspaces_router)