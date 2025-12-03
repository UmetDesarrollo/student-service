from fastapi import APIRouter, Response, status
from app.core.config import settings

router = APIRouter()


@router.post("/logout", status_code=status.HTTP_200_OK)
async def logout(response: Response):
    """
    Endpoint de logout que elimina las cookies de sesión.

    Nota: El logout principal debe hacerse contra auth-service.
    Este endpoint es opcional para limpiar cookies localmente.
    """
    response.delete_cookie(
        key=settings.ACCESS_TOKEN_COOKIE,
        domain=settings.COOKIE_DOMAIN if settings.COOKIE_DOMAIN != "localhost" else None
    )
    response.delete_cookie(
        key=settings.REFRESH_TOKEN_COOKIE,
        domain=settings.COOKIE_DOMAIN if settings.COOKIE_DOMAIN != "localhost" else None
    )

    return {"message": "Cookies eliminadas localmente"}
