from fastapi import APIRouter, Depends, HTTPException, status
from typing import List
from app.models.schemas import AlumnoResponse
from app.api.deps import get_current_user

router = APIRouter()

# Datos ficticios de carreras (después se obtendrán de la BD)
CARRERAS_MOCK = [
    {
        "id": 1,
        "codigo": "ISC-2020",
        "nombre": "Ingeniería en Sistemas Computacionales",
        "programa": {
            "id": 1,
            "codigo": "PREG",
            "nombre": "Pregrado"
        },
        "sede": {
            "id": 1,
            "nombre": "Campus Principal"
        },
        "estado": "activo",
        "periodo_ingreso": "2022-1"
    },
    {
        "id": 2,
        "codigo": "MBA-2021",
        "nombre": "Maestría en Administración de Empresas",
        "programa": {
            "id": 2,
            "codigo": "POST",
            "nombre": "Postgrado"
        },
        "sede": {
            "id": 1,
            "nombre": "Campus Principal"
        },
        "estado": "activo",
        "periodo_ingreso": "2024-1"
    }
]


@router.get(
    "/me",
    response_model=dict,
    summary="Obtener información del alumno actual"
)
async def get_current_alumno(current_user: dict = Depends(get_current_user)):
    """
    Endpoint protegido que requiere autenticación mediante cookie.
    Retorna la información del alumno actual.
    """
    return {
        "message": "Datos del alumno autenticado",
        "alumno": current_user
    }


@router.get(
    "/me/carreras",
    response_model=dict,
    summary="Obtener carreras del alumno actual"
)
async def get_carreras_alumno(current_user: dict = Depends(get_current_user)):
    """
    Retorna las carreras en las que está inscrito el alumno actual.
    Un alumno puede tener múltiples carreras (pregrado, postgrado, etc.)
    """
    # TODO: Obtener carreras reales de la BD basado en current_user["id"]
    return {
        "carreras": CARRERAS_MOCK
    }


@router.get(
    "/",
    response_model=dict,
    summary="Listar todos los alumnos"
)
async def list_alumnos(current_user: dict = Depends(get_current_user)):
    """
    Endpoint protegido para listar alumnos.
    Solo accesible con autenticación válida.
    """
    # Aquí iría la lógica para obtener alumnos de la base de datos
    return {
        "message": "Lista de alumnos",
        "alumnos": [],
        "authenticated_user": current_user.get("email")
    }


@router.get(
    "/{alumno_id}",
    response_model=dict,
    summary="Obtener un alumno por ID"
)
async def get_alumno(
    alumno_id: int,
    current_user: dict = Depends(get_current_user)
):
    """
    Endpoint protegido para obtener un alumno específico.
    """
    # Aquí iría la lógica para obtener el alumno de la base de datos
    return {
        "message": f"Alumno {alumno_id}",
        "alumno": {"id": alumno_id, "nombre": "Ejemplo"},
        "requested_by": current_user.get("email")
    }
