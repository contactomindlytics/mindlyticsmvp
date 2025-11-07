# Despliegue: WAF/Cache, Pooler Supabase, Alembic y Healthchecks

## Cloudflare WAF y Performance
- WAF básico: activar reglas OWASP, bloquear bots comunes y países según política. WAF: Es un cortafuegos diseñado específicamente para proteger aplicaciones web de ataques. 
- gzip/brotli: habilitar compresión automática.
- Cache estática: páginas y assets en `/static/` y `/docs/` con TTL ≥ 1h.
- Cache de API: no cachear endpoints mutables; cachear GET públicos con `Cache-Control` adecuado.
** Optimiza el rendimiento y la seguridad de un sitio web utilizando CloudFlare como WAF (Web Application Firewall) y CDN (Content Delivery Network)

## Rate limiting
- Aplicado en aplicación (middleware) con límites `per_minute` y `per_hour` desde `Settings`.
- Si `REDIS_URL` disponible, migrar a backend Redis (key por `user_id|company_id` + sliding window) para despliegues multi-instances.

## Supabase Pooler (6543)
- Usar DSN del pooler: puerto `6543` en producción.
- Revisar `pool_size` y `max_overflow` mediante métricas del driver/SQLAlchemy.
- Alertas cuando la tasa de espera del pool > 5%.

## Migraciones Alembic
- Ejecutar en despliegue: `make db-upgrade` (equiv. `alembic upgrade head`).
- Bloquear inicio si migración falla; registrar métricas de duración.

## Healthchecks
- Endpoint `/health` ya disponible; integrar con el orquestador para checks de liveness/readiness.
- Local: `make health` para ver respuesta.

## Smoke perf /health
- Requiere servidor levantado (`uvicorn src.main:app --host 127.0.0.1 --port 8000`).
- Opciones:
  - k6: `k6 run -e TARGET=http://localhost:8000/health - <(echo 'import http from "k6/http"; export default function(){ http.get(__ENV.TARGET); }')` con `--vus 10 --duration 10s` para aproximar 100 req/s.
  - autocannon: `npx autocannon -d 10 -c 100 http://localhost:8000/health`.
- Observar p95 y errores; ajustar pool y límites si p95 degrada o aparecen timeouts.