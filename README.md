# AI Analysis REST API

[![DevSecOps](https://github.com/jorgemusin2005-droid/API-REST-Escalable-para-Integraci-n-de-Modelos-de-Inteligencia-Artificial/actions/workflows/devsecops.yml/badge.svg)](https://github.com/jorgemusin2005-droid/API-REST-Escalable-para-Integraci-n-de-Modelos-de-Inteligencia-Artificial/actions/workflows/devsecops.yml)

![Python](https://img.shields.io/badge/Python-3.12-blue)
![FastAPI](https://img.shields.io/badge/FastAPI-0.115-green)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-16-blue)
![SQLAlchemy](https://img.shields.io/badge/SQLAlchemy-2.0-red)
![Docker](https://img.shields.io/badge/Docker-ready-blue)

Backend REST escalable para gestionar usuarios, proyectos, documentos e inferencia de IA mock. El sistema persiste resultados de analisis en PostgreSQL y expone endpoints de analitica basados en agregaciones SQL.

## Arquitectura

```mermaid
flowchart LR
    Client[Client / Swagger / Script] --> API[FastAPI REST API]
    API --> Auth[JWT Auth]
    API --> Services[Business Services]
    Services --> Analyzer[Mock Text Analyzer]
    Services --> DB[(PostgreSQL 16)]
    DB --> Analytics[SQL Analytics]
    Analytics --> API
```

## Tecnologias

- FastAPI con OpenAPI/Swagger automatico.
- SQLAlchemy 2.0 con modelos tipados mediante `Mapped`.
- PostgreSQL 16 con UUID, JSONB, indices y agregaciones SQL.
- Alembic para migraciones reproducibles.
- JWT OAuth2 Bearer para autenticacion.
- Docker y Docker Compose para ejecucion local.

## Guia De Instalacion

1. Crea el archivo `.env`:

```powershell
Copy-Item .env.example .env
```

2. Genera un secreto local y actualiza `SECRET_KEY` en `.env`:

```powershell
python -c "import secrets; print(secrets.token_urlsafe(48))"
```

Escribe la contraseña literal entre comillas simples en `POSTGRES_PASSWORD` en el archivo `.env`. Configura `DATABASE_URL` con una DSN que use `postgres:5432` dentro de Compose y codifica los caracteres reservados del usuario y la contraseña sólo dentro de esa DSN.

3. Levanta la API y PostgreSQL:

```powershell
docker compose up --build
```

El contenedor de la API ejecuta automaticamente:

```text
alembic upgrade head
```

4. Abre Swagger UI:

```text
http://localhost:8000/docs
```

5. Healthcheck:

```text
http://localhost:8000/health
```

6. Metricas:

```text
http://localhost:8000/api/v1/metrics
```

## Flujo Principal

1. Registrar usuario: `POST /api/v1/users/`
2. Login JWT: `POST /api/v1/auth/login/access-token`
3. Autorizar en Swagger con Bearer token.
4. Crear proyecto: `POST /api/v1/projects/`
5. Crear documento: `POST /api/v1/projects/{project_id}/documents`
6. Lanzar analisis: `POST /api/v1/documents/{document_id}/analysis`
7. Consultar analiticas:
   - `GET /api/v1/projects/{project_id}/analytics/sentiment-distribution`
   - `GET /api/v1/projects/{project_id}/analytics/categories`

## Script De Validacion

Instala `requests` si no lo tienes disponible:

```powershell
python -m pip install requests
```

Ejecuta el flujo completo:

```powershell
python scripts/test_flow.py --base-url http://localhost:8000/api/v1
```

## Highlights Tecnicos

- Arquitectura modular con separacion entre endpoints, schemas, modelos ORM y servicios.
- Seguridad por JWT y filtrado por propietario en cada query sensible.
- Row-level filtering aplicado desde SQL: los recursos se consultan con `user_id` en el filtro.
- PostgreSQL JSONB para metadata flexible de documentos y resultados.
- Consultas SQL avanzadas con `sqlalchemy.text()` para distribucion de sentimiento y ranking de categorias.
- Migraciones reproducibles con Alembic.
- Dockerfile multi-stage con usuario no-root.
- Preparado para evolucionar a Celery + Redis para inferencia asincrona.

## Documentacion

- [API Guide](docs/api-guide.md)

## Security Considerations

Usa una clave JWT aleatoria y única. La verificación requiere HS256, expiración y un usuario válido. Los puertos se publican en loopback. Se incluye una revisión inicial de Alembic para bases vacías. Si ya existe un esquema en uso, verifica su equivalencia antes de registrar la revisión.
