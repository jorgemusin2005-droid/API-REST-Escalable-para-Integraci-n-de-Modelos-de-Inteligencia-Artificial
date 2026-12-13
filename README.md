# API de análisis documental con FastAPI

[![DevSecOps](https://github.com/jorgemusin2005-droid/API-REST-Escalable-para-Integraci-n-de-Modelos-de-Inteligencia-Artificial/actions/workflows/devsecops.yml/badge.svg)](https://github.com/jorgemusin2005-droid/API-REST-Escalable-para-Integraci-n-de-Modelos-de-Inteligencia-Artificial/actions/workflows/devsecops.yml)

Un usuario crea un proyecto, registra documentos y consulta estadísticas de sus análisis. FastAPI gestiona las peticiones, PostgreSQL guarda los resultados y las consultas SQL agrupan los datos por proyecto.

[Guía de la API](docs/api-guide.md) · [Prueba de integración](scripts/test_flow.py) · [Migración inicial](migrations/versions/0001_initial_schema.py) · [Pruebas de configuración](tests/test_security.py)

## Qué demuestra la aplicación

| Componente | Comportamiento que puedes revisar |
| --- | --- |
| [Acceso a documentos](app/api/v1/endpoints/analysis.py) | El endpoint comprueba el identificador del documento y el propietario de su proyecto antes de iniciar el análisis. |
| [Analizador simulado](app/services/ai/mock_text_analyzer.py) | Normaliza los espacios y crea un extracto de hasta 180 caracteres. Elige de forma aleatoria el sentimiento, la confianza y las categorías. |
| [Persistencia](app/services/analysis_service.py) | Almacena el trabajo de análisis y sus resultados en PostgreSQL. |
| [Analítica](app/services/analytics_service.py) | Calcula la distribución de sentimiento y el recuento de categorías mediante SQL. |

La simulación permite probar el recorrido completo sin descargar un modelo ni contratar un servicio externo. Dos ejecuciones sobre el mismo texto pueden devolver etiquetas distintas. Esos valores sirven para probar la integración y carecen de valor predictivo.

## Arquitectura

```mermaid
flowchart LR
    Client["Swagger UI o cliente HTTP"] --> API["FastAPI"]
    API --> Auth["Autenticación JWT"]
    API --> Analysis["Análisis de documento"]
    Analysis --> Mock["Analizador simulado"]
    Mock --> Storage["SQLAlchemy"]
    Storage --> DB[("PostgreSQL 16")]
    API --> Reports["Consultas agregadas"]
    Reports --> DB
```

El proyecto usa Python, FastAPI, Pydantic, SQLAlchemy, Alembic y Docker Compose.

## Arranque local

Desde la raíz, crea un archivo de configuración y genera una clave local para `SECRET_KEY`. En PowerShell puedes hacerlo así.

```powershell
Copy-Item .env.example .env
python -c "import secrets; print(secrets.token_urlsafe(48))"
```

Copia la clave en `.env`. Define una contraseña diferente para `POSTGRES_PASSWORD`, entre comillas simples. Configura `DATABASE_URL` con el mismo usuario, contraseña y base de datos. Dentro de Compose, PostgreSQL escucha en `postgres:5432`. Codifica los caracteres reservados del usuario y la contraseña solo en la URL de conexión. Mantén `.env` fuera del repositorio.

```sh
docker compose config --quiet
docker compose up --build --wait --wait-timeout 120
```

El contenedor ejecuta `alembic upgrade head` al arrancar. Abre [Swagger UI](http://127.0.0.1:8000/docs), comprueba [el estado de la API](http://127.0.0.1:8000/health) o consulta [las métricas](http://127.0.0.1:8000/api/v1/metrics).

## Verificar el recorrido de un documento

El [flujo de integración continua](.github/workflows/devsecops.yml) levanta la aplicación y ejecuta el mismo script que puedes usar en local.

```sh
python -m pip install requests
python scripts/test_flow.py --base-url http://127.0.0.1:8000/api/v1
```

1. El script genera un usuario de prueba e inicia sesión para obtener un token.
2. Crea un proyecto y un documento de ejemplo.
3. Solicita el análisis del documento y consulta dos agregados del proyecto.
4. Si el recorrido se completa, imprime `Flow completed successfully.`, los identificadores del proyecto, documento y análisis, la distribución de sentimiento y las categorías.

Cada ejecución crea datos en la base local. Para detener los servicios y conservar el volumen usa `docker compose down`.

## Límites de la demo

La inferencia es síncrona y simulada. El script verifica respuestas HTTP y la disponibilidad de los resultados. La precisión de un clasificador y la capacidad bajo carga requerirían pruebas independientes.

Los puertos se publican en la interfaz local. La configuración JWT exige HS256, expiración y un usuario válido. La migración inicial se ha previsto para una base vacía. Si ya hay tablas, comprueba la equivalencia del esquema antes de registrar la revisión.
