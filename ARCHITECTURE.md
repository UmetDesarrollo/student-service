# Arquitectura del Sistema

## Diagrama de Flujo

```
┌─────────────────┐
│   Frontend      │
│   (React.js)    │
└────────┬────────┘
         │
         │ 1. POST /api/v1/auth/login
         │    {email, password}
         ↓
┌─────────────────────────────┐
│     auth-service            │
│     (Puerto 8000)           │
│                             │
│  • Valida credenciales      │
│  • Genera JWT tokens        │
│  • Establece cookies:       │
│    - access_token (httpOnly)│
│    - refresh_token (httpOnly)│
│                             │
│  Response:                  │
│  {                          │
│    access_token: "jwt...",  │
│    refresh_token: "jwt...", │
│    user: {...},             │
│    roles: [...]             │
│  }                          │
└─────────────────────────────┘
         │
         │ 2. Set-Cookie headers
         ↓
┌─────────────────┐
│   Frontend      │
│                 │
│ Cookies guardadas│
│ automáticamente  │
│ por el navegador │
└────────┬────────┘
         │
         │ 3. GET /api/v1/alumnos/me
         │    Cookie: access_token=jwt...
         ↓
┌─────────────────────────────┐
│   alumno-service            │
│   (Puerto 8001)             │
│                             │
│  • Extrae cookie            │
│  • Valida token con         │
│    auth-service             │
│  • Retorna datos protegidos │
└─────────────────────────────┘
         │
         │ 4. Validar token
         ↓
┌─────────────────────────────┐
│     auth-service            │
│                             │
│  GET /api/v1/auth/verify    │
│  Authorization: Bearer jwt  │
│                             │
│  Response:                  │
│  {                          │
│    id: 1,                   │
│    email: "user@mail.com",  │
│    roles: ["alumno"]        │
│  }                          │
└─────────────────────────────┘
```

## Responsabilidades de Cada Servicio

### auth-service (Puerto 8000)
- **Responsabilidades:**
  - Gestión de usuarios (registro, login, logout)
  - Generación y validación de JWT tokens
  - Establecer cookies httpOnly con tokens
  - Verificar tokens para otros servicios
  - Refresh de tokens

- **Endpoints principales:**
  - `POST /api/v1/auth/register` - Registro de usuarios
  - `POST /api/v1/auth/login` - Login (establece cookies)
  - `POST /api/v1/auth/logout` - Logout (elimina cookies)
  - `POST /api/v1/auth/refresh` - Refrescar access_token
  - `GET /api/v1/auth/verify` - Verificar token (para otros servicios)

### alumno-service (Puerto 8001)
- **Responsabilidades:**
  - Gestión de datos de alumnos
  - Validación de tokens mediante auth-service
  - Lógica de negocio específica de alumnos
  - CRUD de alumnos

- **Endpoints principales:**
  - `GET /api/v1/alumnos/me` - Datos del alumno autenticado
  - `GET /api/v1/alumnos/` - Listar alumnos
  - `GET /api/v1/alumnos/{id}` - Obtener alumno por ID
  - `POST /api/v1/alumnos/` - Crear alumno
  - `PUT /api/v1/alumnos/{id}` - Actualizar alumno
  - `DELETE /api/v1/alumnos/{id}` - Eliminar alumno

### Frontend (Puerto 3000)
- **Responsabilidades:**
  - Interfaz de usuario
  - Gestión de estado de autenticación
  - Llamadas a servicios con `credentials: 'include'`
  - Manejo de errores 401 (sesión expirada)

## Flujo de Autenticación Detallado

### 1. Login
```javascript
// Frontend llama directamente a auth-service
POST http://localhost:8000/api/v1/auth/login
Body: { email: "user@mail.com", password: "pass123" }
Headers: { credentials: 'include' }

// auth-service responde con:
Response Headers:
  Set-Cookie: access_token=eyJhbGc...; HttpOnly; Secure; SameSite=Lax
  Set-Cookie: refresh_token=eyJhbGc...; HttpOnly; Secure; SameSite=Lax

Response Body:
{
  "access_token": "eyJhbGc...",
  "refresh_token": "eyJhbGc...",
  "user": {
    "id": 1,
    "email": "user@mail.com",
    "nombre": "Juan"
  },
  "roles": ["alumno"]
}
```

### 2. Petición a alumno-service
```javascript
// Frontend llama a alumno-service (cookies se envían automáticamente)
GET http://localhost:8001/api/v1/alumnos/me
Headers:
  Cookie: access_token=eyJhbGc...
  credentials: 'include'

// alumno-service internamente:
1. Extrae access_token de la cookie
2. Llama a auth-service para validar:
   GET http://localhost:8000/api/v1/auth/verify
   Authorization: Bearer eyJhbGc...
3. auth-service retorna datos del usuario
4. alumno-service retorna datos protegidos
```

### 3. Token Expirado (401)
```javascript
// Si el access_token expiró:
GET http://localhost:8001/api/v1/alumnos/me
Response: 401 Unauthorized

// Frontend intenta refresh:
POST http://localhost:8000/api/v1/auth/refresh
Headers:
  Cookie: refresh_token=eyJhbGc...
  credentials: 'include'

// auth-service genera nuevo access_token:
Response Headers:
  Set-Cookie: access_token=eyNEW...; HttpOnly; Secure; SameSite=Lax

Response Body:
{
  "access_token": "eyNEW..."
}

// Frontend reintenta la petición original con el nuevo token
```

### 4. Logout
```javascript
// Frontend llama a auth-service
POST http://localhost:8000/api/v1/auth/logout
Headers:
  credentials: 'include'

// auth-service elimina cookies:
Response Headers:
  Set-Cookie: access_token=; Max-Age=0
  Set-Cookie: refresh_token=; Max-Age=0

Response Body:
{
  "message": "Logout exitoso"
}
```

## Configuración de Cookies

### Cookies establecidas por auth-service:

```python
response.set_cookie(
    key="access_token",
    value=jwt_token,
    httponly=True,        # No accesible desde JavaScript (protección XSS)
    secure=True,          # Solo HTTPS en producción
    samesite="lax",       # Protección CSRF
    max_age=900,          # 15 minutos
    domain="localhost",   # Dominio de la cookie
    path="/"              # Disponible en todas las rutas
)

response.set_cookie(
    key="refresh_token",
    value=refresh_jwt_token,
    httponly=True,
    secure=True,
    samesite="strict",    # Más restrictivo para refresh tokens
    max_age=604800,       # 7 días
    domain="localhost",
    path="/api/v1/auth/refresh"  # Solo disponible para refresh
)
```

## CORS Configuration

### auth-service:
```python
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=True,  # CRÍTICO para cookies
    allow_methods=["*"],
    allow_headers=["*"],
)
```

### alumno-service:
```python
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=True,  # CRÍTICO para cookies
    allow_methods=["*"],
    allow_headers=["*"],
)
```

## Seguridad

### Protecciones Implementadas:

1. **XSS (Cross-Site Scripting)**
   - Cookies httpOnly no son accesibles desde JavaScript
   - Los tokens no se exponen al localStorage

2. **CSRF (Cross-Site Request Forgery)**
   - SameSite=Lax/Strict en cookies
   - CORS configurado con allow_credentials

3. **Man-in-the-Middle**
   - Secure=True en producción (requiere HTTPS)
   - Tokens encriptados con algoritmo HS256/RS256

4. **Token Expiration**
   - access_token: corta vida (15 min)
   - refresh_token: vida media (7 días)
   - Rotación de tokens en cada refresh

### Checklist de Seguridad para Producción:

- [ ] Usar HTTPS en todos los servicios
- [ ] `COOKIE_SECURE=True` en variables de entorno
- [ ] `SameSite=Strict` para refresh tokens
- [ ] SECRET_KEY fuerte y seguro (>32 caracteres)
- [ ] Implementar rate limiting en endpoints de auth
- [ ] Agregar logging de intentos de autenticación
- [ ] Implementar blacklist de tokens revocados
- [ ] Validar CORS origins específicos (no usar "*")
- [ ] Implementar refresh token rotation
- [ ] Agregar monitoring y alertas de seguridad

## Variables de Entorno

### auth-service (.env)
```bash
SECRET_KEY=tu-clave-secreta-muy-segura-mayor-32-caracteres
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=15
REFRESH_TOKEN_EXPIRE_DAYS=7
FRONTEND_URL=http://localhost:3000
COOKIE_SECURE=False  # True en producción
```

### alumno-service (.env)
```bash
AUTH_SERVICE_URL=http://localhost:8000
SECRET_KEY=tu-clave-secreta-muy-segura-mayor-32-caracteres  # Igual que auth-service
ACCESS_TOKEN_COOKIE=access_token
REFRESH_TOKEN_COOKIE=refresh_token
FRONTEND_URL=http://localhost:3000
COOKIE_DOMAIN=localhost
```

## Escalabilidad

### Para múltiples servicios:

Puedes agregar más microservicios siguiendo el mismo patrón:

```
Frontend
  ├─→ auth-service (login/logout)
  ├─→ alumno-service (gestión alumnos)
  ├─→ curso-service (gestión cursos)
  ├─→ calificacion-service (gestión calificaciones)
  └─→ notificacion-service (notificaciones)

Todos los servicios:
- Extraen tokens de cookies
- Validan con auth-service
- Requieren credentials: 'include' desde frontend
```

Cada servicio replica la misma estructura de `alumno-service`:
1. Dependency `get_current_user` que extrae y valida el token
2. Endpoints protegidos usando `Depends(get_current_user)`
3. CORS configurado con `allow_credentials=True`
