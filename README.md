# Flask API: Athena -> PostgreSQL

API en Flask para:
- Ejecutar consultas en AWS Athena.
- Guardar los resultados en PostgreSQL.
- Exponer los datos guardados vía endpoints protegidos.
- Autenticación por `API KEY` + `API SECRET`.

## Requisitos
- Python 3.10+
- PostgreSQL
- Credenciales AWS disponibles para `boto3` (variables de entorno, perfil, rol, etc.)
- Bucket S3 para resultados de Athena

## Instalación
```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
```

## Variables de entorno
- `DATABASE_URL`: conexión a PostgreSQL
- `API_KEY`: API key esperada
- `API_SECRET`: API secret esperado
- `AWS_REGION`: región de Athena (default `us-east-1`)
- `ATHENA_OUTPUT_LOCATION`: ruta S3 para resultados de Athena

## Ejecutar
```bash
python run.py
```

## Endpoints
Base URL: `http://localhost:5000/api/v1`

### 1) Health
`GET /health`

### 2) Ingestar desde Athena
`POST /ingest/athena`

Headers:
- `X-API-KEY`
- `X-API-SECRET`
- `Content-Type: application/json`

Body ejemplo:
```json
{
  "database": "mi_base_athena",
  "query": "SELECT id, nombre FROM mi_tabla LIMIT 10",
  "output_location": "s3://mi-bucket-athena/results/"
}
```

> `output_location` es opcional en el body si ya definiste `ATHENA_OUTPUT_LOCATION`.

### 3) Listar datos guardados
`GET /records?limit=50&offset=0`

Headers:
- `X-API-KEY`
- `X-API-SECRET`

### 4) Obtener un registro
`GET /records/<record_id>`

Headers:
- `X-API-KEY`
- `X-API-SECRET`

## cURL de ejemplo
```bash
curl -X POST 'http://localhost:5000/api/v1/ingest/athena' \
  -H 'Content-Type: application/json' \
  -H 'X-API-KEY: your-api-key' \
  -H 'X-API-SECRET: your-api-secret' \
  -d '{
    "database": "mi_base_athena",
    "query": "SELECT * FROM mi_tabla LIMIT 5",
    "output_location": "s3://mi-bucket-athena/results/"
  }'
```

## Notas
- Se crea automáticamente la tabla `athena_records` al iniciar la app.
- Cada fila retornada por Athena se guarda como JSON (`payload`) en PostgreSQL.
- Si Athena falla, el endpoint responde con error HTTP 502.
