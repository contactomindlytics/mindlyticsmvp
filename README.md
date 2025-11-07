# MindLytics MVP

Backend MVP para MindLytics - SaaS con integraciones de Google y ruteo de IA.

## 🚀 Stack Tecnológico

- **Python 3.12**
- **FastAPI** - Framework web moderno y rápido
- **SQLAlchemy 2.x** - ORM avanzado
- **Alembic** - Migraciones de base de datos
- **Pydantic v2** - Validación de datos
- **PostgreSQL** (Supabase) - Base de datos
- **Google APIs** - Calendar, Drive, Gmail
- **JWT** - Autenticación
- **Logs JSON** - Logging estructurado

## 📁 Estructura del Proyecto

```
mindlytics_mvp/
├── src/
│   ├── api/
│   │   └── routers/          # Endpoints de la API
│   ├── core/
│   │   ├── config.py         # Configuración de la aplicación
│   │   ├── logging.py        # Configuración de logs JSON
│   │   ├── errors.py         # Manejadores de errores
│   │   └── deps.py           # Dependencias comunes
│   ├── domain/
│   │   ├── models/           # Modelos SQLAlchemy
│   │   ├── schemas/          # Esquemas Pydantic
│   │   ├── repositories/     # Capa de acceso a datos
│   │   └── services/         # Lógica de negocio
│   └── sync/                 # Sincronización con APIs externas
├── alembic/                  # Migraciones de BD
├── tests/                    # Tests
├── pyproject.toml           # Dependencias y configuración
├── Dockerfile               # Containerización
├── .env.example             # Variables de entorno de ejemplo
└── README.md                # Este archivo
```

## 🛠️ Configuración del Entorno

1. **Clonar el repositorio**
   ```bash
   git clone <repository-url>
   cd mindlytics_mvp
   ```

2. **Crear entorno virtual**
   ```bash
   python -m venv venv
   source venv/bin/activate  # En Windows: venv\Scripts\activate
   ```

3. **Instalar dependencias**
   ```bash
   pip install -e .
   ```

4. **Configurar variables de entorno**
   ```bash
   cp .env.example .env
   # Editar .env con tus valores reales
   ```

5. **Ejecutar la aplicación**
   ```bash
   uvicorn src.main:app --reload
   ```

## 🔧 Variables de Entorno

Consulta `.env.example` para ver todas las variables necesarias:

- **APP_ENV**: Entorno de la aplicación (development/production)
- **SECRET_KEY**: Clave secreta para JWT
- **SUPABASE_URL**: URL de tu proyecto Supabase
- **GOOGLE_CLIENT_ID**: ID de cliente de Google OAuth
- **AI_PROVIDER**: Proveedor de IA (openai, anthropic, etc.)

### Buenas prácticas de secretos y conexión a BD

- Mantén `.env` y variantes fuera de control de versiones (ya están en `.gitignore`).
- Usa el pooler de Supabase con puerto `6543` y `sslmode=require`.
- Utiliza un usuario de base de datos de mínimos privilegios (evita `postgres`).
- Separa secretos por entorno usando archivos: `.env.development`, `.env.staging`, `.env.production`.
- En CI/CD, inyecta secretos desde el gestor de secretos (GitHub Actions, Docker secrets, Kubernetes Secrets).
- No loguees la URI completa de la BD; el código usa variables desde configuración sin imprimirlas.

Ejemplo URI segura:

```
SUPABASE_DB_URI=postgresql://app_user:change-me@aws-1-sa-east-1.pooler.supabase.com:6543/postgres?sslmode=require
```

Archivos de ejemplo añadidos:
- `.env.development.example`
- `.env.production.example`

## 🏥 Endpoints de Salud

- `GET /health` - Estado de la aplicación
- `GET /version` - Versión de la aplicación

## 🐳 Docker

```bash
# Construir imagen
docker build -t mindlytics-mvp .

# Ejecutar contenedor
docker run -p 8080:8080 -e PORT=8080 --env-file .env mindlytics-mvp
```

## ☁️ Cloud Run (Google Cloud)

Despliegue recomendado usando Cloud Run. La aplicación lee `PORT` del entorno y expone `/health` para health checks.

1. Configura Artifact Registry y autentica Docker:
   ```bash
   gcloud auth login
   gcloud auth configure-docker
   gcloud config set project <tu-proyecto>
   gcloud services enable run.googleapis.com artifactregistry.googleapis.com
   ```

2. Construye y sube la imagen:
   ```bash
   REGION=us-central1
   REPO=mindlytics
   IMAGE=backend
   gcloud artifacts repositories create $REPO --repository-format=docker --location=$REGION --description="MindLytics"
   docker build -t $REGION-docker.pkg.dev/$(gcloud config get-value project)/$REPO/$IMAGE:latest .
   docker push $REGION-docker.pkg.dev/$(gcloud config get-value project)/$REPO/$IMAGE:latest
   ```

3. Despliega en Cloud Run (sin servidor):
   ```bash
   gcloud run deploy mindlytics-backend \
     --image $REGION-docker.pkg.dev/$(gcloud config get-value project)/$REPO/$IMAGE:latest \
     --region $REGION \
     --platform managed \
     --allow-unauthenticated \
     --port 8080 \
     --memory 512Mi \
     --cpu 1 \
     --max-instances 3 \
     --set-env-vars APP_ENV=production,SECRET_KEY=<secret>,SUPABASE_URL=<url>,SUPABASE_DB_URI=<uri>,GOOGLE_CLIENT_ID=<id>,GOOGLE_CLIENT_SECRET=<secret>,GOOGLE_REDIRECT_URI=<uri>,OPENAI_API_KEY=<key>
   ```

4. Verifica health:
   ```bash
   curl -s https://<service-url>/health | jq
   ```

## 🗄️ Migraciones con Alembic

Ejecuta migraciones antes de levantar el servicio en producción.

```bash
# Instalar herramientas (opcional en entorno local)
source .venv/bin/activate

# Revisar estado actual
alembic current -v | tee evidence/alembic_current.txt
alembic history -v | tee evidence/alembic_history.txt

# Generar una nueva migración (si hiciste cambios en modelos)
alembic revision -m "<tu mensaje>"

# Aplicar migraciones al head
alembic upgrade head

# (Opcional) Generar SQL del upgrade
alembic upgrade head --sql | tee evidence/alembic_upgrade_head.sql
```

Notas:
- Usa `SUPABASE_DB_URI` con `sslmode=require` y el pooler (`6543`).
- En CI/CD, ejecuta `alembic upgrade head` antes del despliegue.
- No expongas secretos en logs; usa variables de entorno.

## 🧪 Testing

```bash
# Ejecutar tests
pytest

# Con cobertura
pytest --cov=src
```

## 📝 Principios de Desarrollo

- **Código limpio y modular**
- **Capas claras**: routers → services → repositories → models/schemas
- **Nombres explícitos**
- **Sin archivos gigantes**
- **Logs JSON estructurados**
- **Separación de responsabilidades**

## 🏢 Modelo de Negocio

- **SaaS multi-empresa** (company/workspace)
- **Un dominio, sin branding por cliente**
- **Señales de Google**: Calendar, Drive, Gmail (metadatos)
- **CRM vía API externa** (solo lectura)
- **IA con ruteo por reglas**:
  - Estándar barato por defecto
  - Premium solo bajo demanda
  - Caché y límites de costo

## 📊 Logging

Los logs se generan en formato JSON para facilitar el análisis y monitoreo:

```json
{
  "timestamp": "2024-01-01T12:00:00Z",
  "level": "INFO",
  "message": "Request processed",
  "request_id": "uuid",
  "user_id": "user123",
  "company_id": "company456"
}
```

## 🚦 Estado del Proyecto

✅ **Completado**:
- Estructura base del proyecto
- Configuración inicial
- Endpoints de salud
- Dockerización

🔄 **En desarrollo**:
- Autenticación con Google
- Modelos de datos
- Integración con Supabase
- Lógica de negocio

## 📄 Licencia

MIT License - ver archivo LICENSE para detalles.