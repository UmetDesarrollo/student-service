#!/bin/bash

# Script para iniciar el servicio alumno-service

# Verificar si el entorno virtual existe
if [ ! -d "venv" ]; then
    echo "Error: Entorno virtual no encontrado"
    echo "Crea el entorno virtual con: python3 -m venv venv"
    exit 1
fi

# Activar entorno virtual
source venv/bin/activate

# Verificar si existe el archivo .env
if [ ! -f ".env" ]; then
    echo "Advertencia: Archivo .env no encontrado"
    echo "Copiando .env.example a .env"
    cp .env.example .env
    echo "Por favor edita .env con tus configuraciones"
    exit 1
fi

# Instalar/actualizar dependencias si es necesario
pip install -q -r requirements.txt

# Iniciar el servicio
echo "Iniciando alumno-service en puerto 8001..."
uvicorn main:app --reload --port 8001 --host 0.0.0.0
