from fastapi import Cookie, HTTPException, status
from typing import Optional, Dict, Any
from app.core.config import settings
from app.core.security import decode_access_token
import logging

logger = logging.getLogger(__name__)


async def get_current_user(
    access_token: Optional[str] = Cookie(None, alias=settings.ACCESS_TOKEN_COOKIE)
) -> Dict[str, Any]:
    """
    Dependency para obtener el usuario actual desde la cookie access_token
    La cookie es establecida por auth-service como httpOnly

    Verifica el token JWT LOCALMENTE (sin llamar a auth-service)
    Esto es mucho más eficiente y evita cuellos de botella
    """
    if not access_token:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="No autenticado - token no encontrado",
            headers={"WWW-Authenticate": "Bearer"}
        )

    # Verificar el token JWT localmente (sin llamar a auth-service)
    user_data = decode_access_token(access_token)

    if not user_data:
        logger.warning("Invalid or expired token")
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token inválido o expirado",
            headers={"WWW-Authenticate": "Bearer"}
        )

    logger.debug(f"User authenticated: {user_data.get('username')}")
    return user_data
