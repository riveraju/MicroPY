# User Service (Microservicio)

Este es un microservicio básico construido en Python usando **FastAPI**.

## Requisitos
- Docker y Docker Compose
- *Alternativamente, Python 3.9+ local para ejecutar sin Docker*

## Cómo ejecutar usando Docker

La forma más sencilla de levantar este microservicio es utilizando Docker Compose.

1. Abre una terminal en este directorio.
2. Ejecuta el siguiente comando para construir y levantar el contenedor:
   ```bash
   docker-compose up -d --build
   ```
3. El microservicio estará disponible en `http://localhost:8000`.

## Documentación Automática (Swagger UI)

Una de las ventajas de FastAPI es que genera documentación interactiva automáticamente. Puedes acceder a ella una vez que el servicio esté corriendo:
- Interfaz Swagger: [http://localhost:8000/docs](http://localhost:8000/docs)
- Interfaz ReDoc: [http://localhost:8000/redoc](http://localhost:8000/redoc)

## Cómo ejecutar localmente (Sin Docker)

Si prefieres ejecutarlo localmente sin contenedores:

1. Crea un entorno virtual e instálalo:
   ```bash
   python -m venv .venv
   # En Windows:
   .venv\Scripts\activate
   # Instalar dependencias:
   pip install -r requirements.txt
   ```
2. Ejecuta el servidor uvicorn:
   ```bash
   uvicorn main:app --host 0.0.0.0 --port 8000 --reload
   ```
   
## Estructura de Endpoints
- `GET /` - Verifica que el servicio esté online.
- `POST /users/` - Crea un nuevo usuario.
- `GET /users/{user_id}` - Obtiene un usuario por ID.
