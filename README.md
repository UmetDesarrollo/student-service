# Alumno Service

Microservicio FastAPI para la gestión de alumnos en una arquitectura de microservicios.

## Arquitectura de Autenticación

Este servicio **NO maneja el login directamente**. La autenticación se realiza mediante el siguiente flujo:

```
Frontend (React)
    ↓ POST /api/v1/auth/login {email, password}
auth-service
    ↓ Valida credenciales
    ↓ Genera JWT tokens
    ↓ Set-Cookie: access_token=jwt (httpOnly, secure)
    ↓ Set-Cookie: refresh_token=jwt (httpOnly, secure)
    ↓ Response JSON: {access_token, refresh_token, user, roles}
Frontend
    ↓ Cookies guardadas automáticamente por el navegador
    ↓ GET /api/v1/alumnos/me
alumno-service
    ↓ Extrae access_token de la cookie
    ↓ Valida token con auth-service
    ↓ Retorna datos protegidos
```

**Puntos clave:**
- El frontend llama **directamente** a `auth-service` para login
- `auth-service` establece cookies httpOnly con los tokens
- `alumno-service` lee esas cookies y valida los tokens
- Todos los endpoints de `alumno-service` (excepto `/health`) requieren autenticación

## Estructura del Proyecto

```
alumno-service/
├── app/
│   ├── api/
│   │   ├── deps.py              # get_current_user dependency
│   │   └── v1/
│   │       ├── endpoints/
│   │       │   ├── auth.py      # Solo logout (opcional)
│   │       │   └── alumnos.py   # CRUD de alumnos (protegido)
│   │       └── router.py        # Router principal v1
│   ├── core/
│   │   ├── config.py            # Configuración
│   │   └── security.py          # Utilidades JWT
│   ├── models/
│   │   └── schemas.py           # Modelos Pydantic
│   └── services/
│       └── auth_client.py       # Cliente para validar tokens con auth-service
├── main.py                      # Punto de entrada FastAPI
├── requirements.txt
├── .env.example
└── README.md
```

## Instalación

1. Activar el entorno virtual:
```bash
source venv/bin/activate  # Linux/Mac
# o
.\venv\Scripts\activate   # Windows
```

2. Instalar dependencias:
```bash
pip install -r requirements.txt
```

3. Configurar variables de entorno:
```bash
cp .env.example .env
# Editar .env con tus valores
```

Variables importantes:
```bash
AUTH_SERVICE_URL=http://localhost:8000    # URL del auth-service
SECRET_KEY=tu-clave-secreta-aqui          # Debe coincidir con auth-service
ACCESS_TOKEN_COOKIE=access_token          # Nombre de la cookie del token
FRONTEND_URL=http://localhost:3000        # URL del frontend para CORS
```

4. Iniciar el servicio:
```bash
./run.sh
# o
uvicorn main:app --reload --port 8001
```

## Endpoints

### Health Check (No protegido)

#### GET /health
Verifica que el servicio está corriendo.

**Response:** (200 OK)
```json
{
  "status": "healthy"
}
```

### Autenticación

#### POST /api/v1/auth/logout
Elimina las cookies localmente (opcional).

**Nota:** El logout principal debe hacerse contra `auth-service`.

**Response:** (200 OK)
```json
{
  "message": "Cookies eliminadas localmente"
}
```

### Alumnos (Todos protegidos - requieren cookie access_token)

#### GET /api/v1/alumnos/me
Obtener información del alumno autenticado.

**Headers:** Cookie con `access_token` (automático desde el navegador)

**Response:** (200 OK)
```json
{
  "message": "Datos del alumno autenticado",
  "alumno": {
    "id": 1,
    "email": "alumno@ejemplo.com",
    "nombre": "Juan",
    "roles": ["alumno"]
  }
}
```

**Errores:**
- `401 Unauthorized`: No hay cookie o token inválido

#### GET /api/v1/alumnos/
Listar todos los alumnos.

#### GET /api/v1/alumnos/{alumno_id}
Obtener un alumno específico por ID.

## Integración con Frontend (React)

### 1. Login (llamar directamente a auth-service)

```javascript
// Login se hace directamente contra auth-service
const loginUser = async (email, password) => {
  const response = await fetch('http://localhost:8000/api/v1/auth/login', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    credentials: 'include', // CRÍTICO: permite recibir cookies httpOnly
    body: JSON.stringify({ email, password })
  });

  if (!response.ok) {
    throw new Error('Credenciales inválidas');
  }

  const data = await response.json();
  // data = { access_token, refresh_token, user, roles }

  // Las cookies ya fueron establecidas automáticamente por auth-service
  return data;
};
```

### 2. Llamadas a alumno-service (con cookies automáticas)

```javascript
// Las cookies se envían automáticamente con credentials: 'include'
const getMyData = async () => {
  const response = await fetch('http://localhost:8001/api/v1/alumnos/me', {
    credentials: 'include' // Envía las cookies automáticamente
  });

  if (response.status === 401) {
    // Token expirado o inválido, redirigir a login
    window.location.href = '/login';
    return;
  }

  return await response.json();
};

const getAllAlumnos = async () => {
  const response = await fetch('http://localhost:8001/api/v1/alumnos/', {
    credentials: 'include'
  });

  if (response.status === 401) {
    window.location.href = '/login';
    return;
  }

  return await response.json();
};
```

### 3. Logout

```javascript
// Opción 1: Logout contra auth-service (recomendado)
const logoutUser = async () => {
  await fetch('http://localhost:8000/api/v1/auth/logout', {
    method: 'POST',
    credentials: 'include'
  });
  window.location.href = '/login';
};

// Opción 2: Logout local contra alumno-service (solo limpia cookies localmente)
const logoutLocal = async () => {
  await fetch('http://localhost:8001/api/v1/auth/logout', {
    method: 'POST',
    credentials: 'include'
  });
};
```

## Cómo funciona la validación de tokens

1. **Extracción**: El middleware lee la cookie `access_token`
2. **Validación**: Llama a `auth-service` endpoint `/api/v1/auth/verify` con el token
3. **Response**: `auth-service` retorna los datos del usuario si el token es válido
4. **Dependency Injection**: FastAPI inyecta los datos del usuario en los endpoints protegidos

Ver `app/api/deps.py:get_current_user` para la implementación.

## Desarrollo

Iniciar con hot-reload:
```bash
uvicorn main:app --reload --port 8001
```

Ver documentación interactiva:
- Swagger UI: http://localhost:8001/docs
- ReDoc: http://localhost:8001/redoc

## Configuración de CORS

El servicio está configurado para aceptar peticiones con cookies desde el frontend:

```python
app.add_middleware(
    CORSMiddleware,
    allow_origins=[settings.FRONTEND_URL],  # http://localhost:3000
    allow_credentials=True,  # CRÍTICO para cookies
    allow_methods=["*"],
    allow_headers=["*"],
)
```

## Notas de Seguridad

- ✅ Las cookies httpOnly NO son accesibles desde JavaScript (protección contra XSS)
- ✅ Las cookies son establecidas por `auth-service` con flags de seguridad apropiados
- ✅ En producción, las cookies deben tener `Secure=True` (requiere HTTPS)
- ✅ `SameSite=Lax` o `Strict` previene CSRF
- ✅ El frontend debe usar `credentials: 'include'` en todas las peticiones

## Requisitos

- Python 3.10+
- `auth-service` corriendo y accesible
- Variables de entorno configuradas correctamente

## Próximos Pasos

- [ ] Integrar base de datos (PostgreSQL/MySQL)
- [ ] Implementar CRUD completo de alumnos
- [ ] Agregar paginación en listados
- [ ] Implementar refresh token rotation
- [ ] Agregar tests unitarios e integración
- [ ] Implementar logging estructurado
- [ ] Agregar health checks avanzados
