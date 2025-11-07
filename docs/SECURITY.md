# Seguridad: KMS/Secret Manager y Rotación de Claves

Este documento describe cómo proteger secretos y tokens y cómo rotarlos.

## Cifrado de tokens de integraciones
- Actual: `src/core/security.encrypt_text` usa Fernet derivado de `SECRET_KEY` para cifrado simétrico.
- Objetivo: usar KMS/Secret Manager (AWS KMS / GCP Secret Manager) para cifrar/descifrar.

### Estrategia
- `prod`: almacenar `encrypted_tokens` usando cifrado envelope.
  - Generar una Data Encryption Key (DEK) simétrica por empresa (o por integración).
  - Cifrar DEK con KMS (Key Encryption Key, KEK) y almacenar DEK cifrado junto al dato.
  - Cifrar el payload con DEK (AES-GCM) y almacenar `encrypted_tokens`.
- `dev/staging`: mantener Fernet local como fallback.

### Rotación de claves
- JWT: rotar `SECRET_KEY` cada 90 días con encabezado `kid`.
  - Mantener 2 claves activas durante período de gracia (24–48h) para validación.
  - Publicar `/.well-known/jwks.json` si se migra a RS256.
- Integraciones: rotar DEK cada 180 días por empresa.
  - Re-cifrar `encrypted_tokens` con nueva DEK; mantener DEK anterior accesible por 7 días.

### Implementación sugerida
- Abstraer cifrado en `src/core/secrets.py` con interfaz:
  - `encrypt_payload(payload: str, company_id: int) -> str`
  - `decrypt_payload(encrypted: str, company_id: int) -> str`
  - Backend: `KMSBackend` (prod) y `LocalFernetBackend` (dev/test).
- Registrar auditoría de rotaciones y accesos (quién, cuándo, motivo).

## Gestión de secretos
- Usar Secret Manager para credenciales (Google, CRM, DB) con versionamiento.
- Inyectar secretos vía variables de entorno en despliegue; nunca en repositorio.
- Alertas cuando una versión de secreto se acerca a expiración (<7 días).

## Alertas y métricas
- Fallos de descifrado => alerta de seguridad (posible corrupción/rotación fallida).
- Métricas diarias de costo de IA por usuario/empresa con umbrales y alertas (80% presupuesto).