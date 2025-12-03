from pydantic_settings import BaseSettings
from typing import List, Union
from pydantic import field_validator


class Settings(BaseSettings):
    # Service
    SERVICE_NAME: str = "alumno-service"
    SERVICE_PORT: int = 8001
    HOST: str = "0.0.0.0"

    # Auth Service
    AUTH_SERVICE_URL: str = "http://localhost:8000"

    # Security
    SECRET_KEY: str
    ALGORITHM: str = "HS256"

    # CORS
    FRONTEND_URL: str = "http://localhost:3000"  # Mantener para compatibilidad
    CORS_ORIGINS: Union[str, List[str]] = "http://localhost:3000,http://localhost:5173"

    @field_validator("CORS_ORIGINS", mode="before")
    @classmethod
    def parse_cors_origins(cls, v):
        """
        Convierte string separado por comas en lista
        Ejemplo: "http://localhost:3000,http://localhost:5173" -> ["http://localhost:3000", "http://localhost:5173"]
        """
        if isinstance(v, str):
            # Si es un string, separar por comas y limpiar espacios
            return [origin.strip() for origin in v.split(",") if origin.strip()]
        return v

    # Cookie Settings (establecidas por auth-service)
    ACCESS_TOKEN_COOKIE: str = "access_token"
    REFRESH_TOKEN_COOKIE: str = "refresh_token"
    COOKIE_DOMAIN: str = "localhost"

    class Config:
        env_file = ".env"
        case_sensitive = True


settings = Settings()
