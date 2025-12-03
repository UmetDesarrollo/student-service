import httpx
from typing import Optional, Dict
from app.core.config import settings


class AuthServiceClient:
    """
    Cliente para comunicarse con el servicio de autenticación
    """

    def __init__(self):
        self.base_url = settings.AUTH_SERVICE_URL
        self.timeout = 10.0

    async def verify_token(self, token: str) -> Optional[Dict]:
        """
        Verifica un token con el auth-service

        Returns:
            Dict con información del usuario si el token es válido
            None si el token es inválido
        """
        try:
            async with httpx.AsyncClient(timeout=self.timeout) as client:
                response = await client.post(
                    f"{self.base_url}/api/v1/auth/verify",
                    json={"token": token},  # Enviar token en el body
                    headers={"Content-Type": "application/json"}
                )

                if response.status_code == 200:
                    return response.json()
                else:
                    return None

        except (httpx.TimeoutException, httpx.RequestError):
            return None


# Instancia singleton
auth_client = AuthServiceClient()
