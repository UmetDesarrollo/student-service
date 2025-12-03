from datetime import datetime
from typing import Optional, Dict, Any
from jose import JWTError, jwt, ExpiredSignatureError
from app.core.config import settings
import logging

logger = logging.getLogger(__name__)


def decode_access_token(token: str) -> Optional[Dict[str, Any]]:
    """
    Decodifica y valida un JWT access token localmente

    Verifica:
    - Firma del token (con SECRET_KEY)
    - Expiración
    - Tipo de token (debe ser "access")

    Returns:
        Dict con payload del token si es válido, None si es inválido
    """
    try:
        # Decodificar y verificar firma + expiración automáticamente
        payload = jwt.decode(
            token,
            settings.SECRET_KEY,
            algorithms=[settings.ALGORITHM]
        )

        # Verificar que sea un access token
        token_type = payload.get("type")
        if token_type != "access":
            logger.warning(f"Token type mismatch: expected 'access', got '{token_type}'")
            return None

        # Verificar que tenga los campos requeridos
        required_fields = ["sub", "username", "email"]
        if not all(field in payload for field in required_fields):
            logger.warning("Token missing required fields")
            return None

        return payload

    except ExpiredSignatureError:
        logger.info("Token has expired")
        return None
    except JWTError as e:
        logger.warning(f"JWT decode error: {e}")
        return None


def verify_token(token: str) -> bool:
    """
    Verifica si un token es válido (wrapper simple)
    """
    payload = decode_access_token(token)
    return payload is not None
