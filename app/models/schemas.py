from pydantic import BaseModel, EmailStr
from typing import Optional
from datetime import datetime


class AlumnoBase(BaseModel):
    nombre: str
    apellido: str
    email: EmailStr
    matricula: str


class AlumnoCreate(AlumnoBase):
    pass


class AlumnoResponse(AlumnoBase):
    id: int
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class ErrorResponse(BaseModel):
    detail: str
