# Documentación de Base de Datos - MindLytics MVP

## 📋 Resumen

Este documento describe la estructura de la base de datos, los modelos SQLAlchemy y los repositorios implementados para el proyecto MindLytics MVP.

## 🗄️ Estructura de la Base de Datos

### Diagrama de Relaciones

```
Companies (1) ──── (N) Users
    │                   │
    │                   └── (1) ──── (N) IntegrationAccounts
    │                   │
    │                   └── (1) ──── (N) ChatMessages
    │                   │
    │                   └── (1) ──── (N) AIRuns
    │
    ├── (1) ──── (N) Projects
    │                   │
    │                   └── (1) ──── (N) Tasks
    │                               │
    │                               ├── (1) ──── (N) Comments
    │                               │
    │                               └── (1) ──── (N) AttachmentLinks
    │
    └── (1) ──── (N) SyncJobLogs
```

## 📊 Tablas y Modelos

### 1. Companies (Empresas)
**Tabla principal que agrupa todos los recursos por empresa**

| Campo | Tipo | Descripción |
|-------|------|-------------|
| `id` | Integer (PK) | Identificador único |
| `name` | String(255) | Nombre de la empresa |
| `created_at` | DateTime(TZ) | Fecha de creación |
| `updated_at` | DateTime(TZ) | Fecha de última actualización |

### 2. Users (Usuarios)
**Usuarios del sistema asociados a una empresa**

| Campo | Tipo | Descripción |
|-------|------|-------------|
| `id` | Integer (PK) | Identificador único |
| `company_id` | Integer (FK) | ID de la empresa propietaria |
| `email` | String(255) | Email del usuario (único) |
| `name` | String(255) | Nombre completo del usuario |
| `role` | String(50) | Rol: admin, member, viewer |
| `picture_url` | String(500) | URL de la foto de perfil |
| `last_login_at` | DateTime(TZ) | Último login del usuario |
| `created_at` | DateTime(TZ) | Fecha de creación |
| `updated_at` | DateTime(TZ) | Fecha de última actualización |

**Índices:**
- `ix_users_company_id` (company_id)
- `ix_users_email` (email, único)

### 3. Projects (Proyectos)
**Proyectos de la empresa**

| Campo | Tipo | Descripción |
|-------|------|-------------|
| `id` | Integer (PK) | Identificador único |
| `company_id` | Integer (FK) | ID de la empresa propietaria |
| `name` | String(255) | Nombre del proyecto |
| `client_alias` | String(255) | Alias del cliente |
| `status` | String(50) | Estado: active, completed, on_hold |
| `created_at` | DateTime(TZ) | Fecha de creación |
| `updated_at` | DateTime(TZ) | Fecha de última actualización |

**Índices:**
- `ix_projects_company_id` (company_id)

### 4. Tasks (Tareas)
**Tareas asociadas a proyectos**

| Campo | Tipo | Descripción |
|-------|------|-------------|
| `id` | Integer (PK) | Identificador único |
| `company_id` | Integer (FK) | ID de la empresa propietaria |
| `project_id` | Integer (FK) | ID del proyecto asociado |
| `title` | String(255) | Título de la tarea |
| `due_date` | DateTime(TZ) | Fecha de vencimiento |
| `assignee_id` | Integer (FK) | ID del usuario asignado |
| `status` | String(50) | Estado: pending, in_progress, completed, cancelled |
| `priority` | String(20) | Prioridad: low, medium, high, urgent |
| `created_at` | DateTime(TZ) | Fecha de creación |
| `updated_at` | DateTime(TZ) | Fecha de última actualización |

**Índices:**
- `ix_tasks_company_id` (company_id)
- `ix_tasks_project_id` (project_id)
- `ix_tasks_assignee_id` (assignee_id)

### 5. Comments (Comentarios)
**Comentarios en tareas**

| Campo | Tipo | Descripción |
|-------|------|-------------|
| `id` | Integer (PK) | Identificador único |
| `company_id` | Integer (FK) | ID de la empresa propietaria |
| `task_id` | Integer (FK) | ID de la tarea asociada |
| `author_id` | Integer (FK) | ID del autor del comentario |
| `body` | Text | Contenido del comentario |
| `created_at` | DateTime(TZ) | Fecha de creación |
| `updated_at` | DateTime(TZ) | Fecha de última actualización |

**Índices:**
- `ix_comments_company_id` (company_id)
- `ix_comments_task_id` (task_id)
- `ix_comments_author_id` (author_id)

### 6. AttachmentLinks (Enlaces de Adjuntos)
**Enlaces a archivos adjuntos en tareas**

| Campo | Tipo | Descripción |
|-------|------|-------------|
| `id` | Integer (PK) | Identificador único |
| `company_id` | Integer (FK) | ID de la empresa propietaria |
| `task_id` | Integer (FK) | ID de la tarea asociada |
| `url` | String(1000) | URL del adjunto |
| `source` | String(100) | Fuente: google_drive, dropbox, etc. |
| `created_at` | DateTime(TZ) | Fecha de creación |
| `updated_at` | DateTime(TZ) | Fecha de última actualización |

**Índices:**
- `ix_attachment_links_company_id` (company_id)
- `ix_attachment_links_task_id` (task_id)

### 7. IntegrationAccounts (Cuentas de Integración)
**Cuentas de integración con servicios externos**

| Campo | Tipo | Descripción |
|-------|------|-------------|
| `id` | Integer (PK) | Identificador único |
| `company_id` | Integer (FK) | ID de la empresa propietaria |
| `user_id` | Integer (FK) | ID del usuario propietario |
| `provider` | String(50) | Proveedor: google, microsoft, etc. |
| `encrypted_tokens` | Text | Tokens encriptados para la integración |
| `scopes` | Text | Scopes/permisos de la integración (JSON) |
| `created_at` | DateTime(TZ) | Fecha de creación |
| `updated_at` | DateTime(TZ) | Fecha de última actualización |

**Índices:**
- `ix_integration_accounts_company_id` (company_id)
- `ix_integration_accounts_user_id` (user_id)

### 8. ChatMessages (Mensajes de Chat)
**Mensajes del chat con IA**

| Campo | Tipo | Descripción |
|-------|------|-------------|
| `id` | Integer (PK) | Identificador único |
| `company_id` | Integer (FK) | ID de la empresa propietaria |
| `user_id` | Integer (FK) | ID del usuario |
| `role` | String(20) | Rol del mensaje: user, assistant |
| `mode` | String(20) | Modo del chat: standard, premium |
| `content` | Text | Contenido del mensaje |
| `prompt_hash` | String(64) | Hash del prompt para caché |
| `created_at` | DateTime(TZ) | Fecha de creación |
| `updated_at` | DateTime(TZ) | Fecha de última actualización |

**Índices:**
- `ix_chat_messages_company_id` (company_id)
- `ix_chat_messages_user_id` (user_id)

### 9. AIRuns (Ejecuciones de IA)
**Registro de uso y costos de IA**

| Campo | Tipo | Descripción |
|-------|------|-------------|
| `id` | Integer (PK) | Identificador único |
| `company_id` | Integer (FK) | ID de la empresa propietaria |
| `user_id` | Integer (FK) | ID del usuario |
| `model` | String(100) | Modelo de IA utilizado |
| `tokens_in` | Integer | Tokens de entrada |
| `tokens_out` | Integer | Tokens de salida |
| `cost_clp` | Numeric(10,2) | Costo en CLP |
| `cached` | Boolean | Si la respuesta fue cacheada |
| `created_at` | DateTime(TZ) | Fecha de creación |
| `updated_at` | DateTime(TZ) | Fecha de última actualización |

**Índices:**
- `ix_ai_runs_company_id` (company_id)
- `ix_ai_runs_user_id` (user_id)

### 10. SyncJobLogs (Logs de Trabajos de Sincronización)
**Registro de trabajos de sincronización**

| Campo | Tipo | Descripción |
|-------|------|-------------|
| `id` | Integer (PK) | Identificador único |
| `company_id` | Integer (FK) | ID de la empresa propietaria |
| `job_type` | String(100) | Tipo de trabajo de sincronización |
| `status` | String(50) | Estado: pending, running, completed, failed |
| `details` | Text | Detalles del trabajo (JSON serializado) |
| `started_at` | DateTime(TZ) | Fecha de inicio del trabajo |
| `ended_at` | DateTime(TZ) | Fecha de finalización del trabajo |
| `created_at` | DateTime(TZ) | Fecha de creación |
| `updated_at` | DateTime(TZ) | Fecha de última actualización |

**Índices:**
- `ix_sync_job_logs_company_id` (company_id)

**Convenciones y nombres oficiales:**
- Nombre de tabla oficial: `sync_job_logs` (plural).
- Tipos de trabajo usados por Integraciones Google: `google_connect`, `google_status`.
- En desarrollo, habilitar `LOG_SYNC_ERRORS=true` para visibilizar excepciones en inserciones de logs.

## 🏗️ Arquitectura de Repositorios

### Jerarquía de Clases

```
BaseRepository<ModelType, CreateSchemaType, UpdateSchemaType>
    │
    └── CompanyOwnedRepository<ModelType, CreateSchemaType, UpdateSchemaType>
            │
            ├── UserRepository
            ├── ProjectRepository
            ├── TaskRepository
            ├── CommentRepository
            ├── AttachmentLinkRepository
            ├── IntegrationAccountRepository
            ├── ChatMessageRepository
            ├── AIRunRepository
            └── SyncJobLogRepository

CompanyRepository (hereda directamente de BaseRepository)
```

### BaseRepository
**Métodos básicos CRUD disponibles en todos los repositorios:**

- `get(db, id)` - Obtener por ID
- `get_multi(db, skip, limit, filters)` - Obtener múltiples con paginación
- `create(db, obj_in)` - Crear nuevo registro
- `update(db, db_obj, obj_in)` - Actualizar registro existente
- `delete(db, id)` - Eliminar por ID

### CompanyOwnedRepository
**Métodos adicionales para entidades que pertenecen a una empresa:**

- `get_by_company(db, company_id, id)` - Obtener por ID dentro de una empresa
- `get_multi_by_company(db, company_id, skip, limit, filters)` - Obtener múltiples por empresa
- `delete_by_company(db, company_id, id)` - Eliminar por ID dentro de una empresa

### Repositorios Específicos

#### UserRepository
**Métodos especializados:**
- `get_by_email(db, email)` - Buscar usuario por email
- `get_by_role(db, company_id, role)` - Obtener usuarios por rol
- `update_last_login(db, user_id)` - Actualizar último login

#### TaskRepository
**Métodos especializados:**
- `get_by_project(db, company_id, project_id)` - Tareas por proyecto
- `get_by_assignee(db, company_id, assignee_id)` - Tareas por asignado
- `get_by_status(db, company_id, status)` - Tareas por estado
- `get_by_priority(db, company_id, priority)` - Tareas por prioridad
- `get_overdue_tasks(db, company_id)` - Tareas vencidas

#### CommentRepository
**Métodos especializados:**
- `get_by_task(db, company_id, task_id)` - Comentarios por tarea
- `get_by_author(db, company_id, author_id)` - Comentarios por autor

#### AttachmentLinkRepository
**Métodos especializados:**
- `get_by_task(db, company_id, task_id)` - Adjuntos por tarea
- `get_by_source(db, company_id, source)` - Adjuntos por fuente

#### IntegrationAccountRepository
**Métodos especializados:**
- `get_by_user(db, company_id, user_id)` - Integraciones por usuario
- `get_by_provider(db, company_id, provider)` - Integraciones por proveedor
- `get_by_user_and_provider(db, company_id, user_id, provider)` - Integración específica

#### ChatMessageRepository
**Métodos especializados:**
- `get_by_user(db, company_id, user_id)` - Mensajes por usuario
- `get_by_mode(db, company_id, mode)` - Mensajes por modo
- `get_by_prompt_hash(db, company_id, prompt_hash)` - Mensajes por hash de prompt

#### AIRunRepository
**Métodos especializados:**
- `get_by_user(db, company_id, user_id)` - Ejecuciones por usuario
- `get_daily_cost_by_user(db, company_id, user_id, date)` - Costo diario por usuario
- `get_monthly_cost_by_company(db, company_id, year, month)` - Costo mensual por empresa
- `get_by_model(db, company_id, model)` - Ejecuciones por modelo

#### SyncJobLogRepository
**Métodos especializados:**
- `get_by_job_type(db, company_id, job_type)` - Logs por tipo de trabajo
- `get_by_status(db, company_id, status)` - Logs por estado
- `get_running_jobs(db, company_id)` - Trabajos en ejecución
- `get_latest_by_job_type(db, company_id, job_type)` - Último log por tipo

## 🔧 Configuración y Migraciones

### Alembic
- **Archivo de configuración:** `alembic.ini`
- **Script de entorno:** `alembic/env.py`
- **Plantilla de migración:** `alembic/script.py.mako`
- **Directorio de versiones:** `alembic/versions/`

### Base de Datos
- **Driver:** `asyncpg` (asíncrono para PostgreSQL)
- **ORM:** SQLAlchemy 2.0 con soporte asíncrono
- **Configuración:** `src/core/database.py`

### Comandos Útiles

```bash
# Generar nueva migración
alembic revision --autogenerate -m "descripción"

# Aplicar migraciones
alembic upgrade head

# Revertir migración
alembic downgrade -1

# Ver historial
alembic history

# Ver migración actual
alembic current
```

## 🧪 Pruebas

El archivo `test_models.py` incluye pruebas para verificar:
- ✅ Importación correcta de todos los modelos
- ✅ Importación correcta de todos los repositorios
- ✅ Configuración de base de datos
- ✅ Estructura de migraciones de Alembic

```bash
# Ejecutar pruebas
python test_models.py
```

## 🔒 Seguridad

- **Aislamiento por empresa:** Todos los repositorios implementan filtrado automático por `company_id`
- **Tokens encriptados:** Los tokens de integración se almacenan encriptados
- **Validación de emails:** Validación automática de formato de email con Pydantic
- **Foreign keys:** Integridad referencial garantizada con CASCADE y SET NULL apropiados

## 📈 Escalabilidad

- **Índices optimizados:** Índices en campos de búsqueda frecuente
- **Paginación:** Soporte nativo para paginación en todos los repositorios
- **Filtros dinámicos:** Sistema de filtros flexible en repositorios base
- **Conexiones asíncronas:** Soporte completo para operaciones asíncronas