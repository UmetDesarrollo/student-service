from fastapi import APIRouter
from app.api.v1.endpoints import auth, alumnos

api_router = APIRouter()

# Incluir routers de cada módulo
api_router.include_router(
    auth.router,
    prefix="/auth",
    tags=["Autenticación"]
)

api_router.include_router(
    alumnos.router,
    prefix="/alumnos",
    tags=["Alumnos"]
)
