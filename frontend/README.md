# MindLytics Frontend MVP

App mínima para probar login/JWT, conexión a Google (signals) y chat con IA contra el backend operativo.

## Stack
- React + TypeScript + Vite
- React Router
- TailwindCSS
- TanStack Query (react-query)
- Zustand (auth store)
- Axios (cliente HTTP)

## Entorno
- Desarrollo local

## Variables `.env`
Crea un archivo `.env` en `frontend/` basado en `.env.example`:
```
VITE_API_BASE_URL=http://localhost:8000
VITE_FRONTEND_URL=http://localhost:5173
VITE_MOCK_JWT=
```
- `VITE_MOCK_JWT` (opcional): pega un JWT de pruebas para login rápido.

## Seguridad
- JWT en memory store y `localStorage` (rehidratación al recargar).
- `Authorization: Bearer <JWT>` automáticamente en cada request.
- Si hay `401` → limpiar sesión y redirigir a `/login`.

## Accesibilidad
- Componentes con roles/labels; foco visible.

## Scripts
- `npm run dev` (Vite dev server)
- `npm run build` (build de producción)
- `npm run preview` (preview del build)

### Cómo validar build y entrega
- Ejecuta `npm run build` y confirma que no aparecen warnings.
- Ejecuta `npm run preview` y visita `http://localhost:4173/`.
- Verifica navegación básica (Dashboard, Settings, Signals, CRM, Chat) y el Command Palette (`Cmd+K`).

## Estructura
```
frontend/
  src/
    pages/ (Login.tsx, AuthCallback.tsx, Dashboard.tsx)
    components/ (GoogleConnectCard.tsx, SignalsCard.tsx, BudgetsCard.tsx, ChatBox.tsx)
    api/ (client.ts, auth.ts, integrations.ts, signals.ts, ai.ts)
    store/ (auth.ts)
    router/ (index.tsx)
    main.tsx, index.css
```

## Flujos
- `/login`
  - Botón “Iniciar sesión con Google (backend)” → GET `/auth/google/start` abre `redirect_url`.
  - Modo Dev: input para pegar `VITE_MOCK_JWT` y “Entrar”.
- `/auth/callback`
  - Lee `?token=...`, guarda token y redirige a `/dashboard`.
- `/dashboard` (vista con tarjetas)
  - Perfil (`GET /auth/me`): nombre y empresa.
  - Conectar Google:
    - Card con estado (`GET /integrations/google/status`) y botón Conectar (`POST /integrations/google/connect` → abre `redirect_url`).
  - Signals rápidas:
    - Calendario (hoy): `GET /signals/calendar/today`
    - Drive recientes: `GET /signals/drive/recent?project_id=`
    - Gmail threads recientes: `GET /signals/gmail/threads/recent`
  - Límites y métricas IA:
    - `GET /limits/budgets` (user/day y company/month).
    - `GET /metrics/ai/costs?group_by=user&window=day`
    - `GET /metrics/ai/costs?group_by=company&window=month`
  - Chat IA:
    - Textarea `message`, checkbox `want_premium`, inputs opcionales `project_id` / `task_id`.
    - `POST /ai/chat` y render de `answer`, `mode_used`, `tools_used`, `cost_estimate_clp`, `cached`, `explanation`.
    - Botón “Repetir” para comprobar caché (mismo prompt).

## Cómo correr
```
cd frontend
npm i
npm run dev
```
- Abre `http://localhost:5173`

### Flujo de login: real vs dev JWT
- Real (OAuth):
  - En `/login`, pulsa “Iniciar sesión con Google (backend)”. Serás redirigido a Google y de vuelta a `/auth/callback` con `?token=...`.
  - El token se guarda y la app navega a `/dashboard`.
- Dev JWT (rápido):
  - Pega un JWT válido en el input y pulsa “Entrar”. Útil para ambientes donde el OAuth no está habilitado.

## QA manual (criterios de aceptación)
- Login/Token:
  - Pegar JWT en `/login` → entrar a `/dashboard` y `GET /auth/me` muestra perfil.
  - Si existe `/auth/google/start` + callback: al volver, se guarda token y entras al dashboard.
- Google Connect:
  - `GET /integrations/google/status` muestra `linked|not_linked`, `scopes`, `has_refresh_token`.
  - Botón Conectar abre `redirect_url` de `POST /integrations/google/connect`.
- Signals:
  - Tres listas paginadas simples: calendario hoy, drive recientes, gmail threads.
- Límites y métricas:
  - `GET /limits/budgets` y `GET /metrics/ai/costs?...` renderizan números (sin NaN).
- Chat IA:
  - Mensaje operativo → `mode_used=standard`.
  - Mensaje largo con `want_premium=true` → si el backend lo permite, `mode_used=premium`; si no, `standard` con `explanation`.
  - Repetir el mismo prompt → `cached=true` y costo ≈ 0.
- Errores:
  - Ante `401`, limpiar sesión y redirigir a `/login` con aviso.
- DX:
  - Scripts `dev`, `build`, `preview`.
  - Documentación `.env` y how-to en README.

## Deploy (opcional) — Vercel

Puedes desplegar el frontend en Vercel fácilmente:

1. Subir el repo y crear un proyecto en Vercel.
2. Configurar variables de entorno en Vercel (Project Settings → Environment Variables):
   - `VITE_API_BASE_URL=https://tu-backend-produccion` (URL pública del backend)
3. Build & Output:
   - Build Command: `npm run build`
   - Output Directory: `dist`
4. Environments:
   - Usa ambientes `Preview` y `Production` con sus respectivos `VITE_API_BASE_URL`.
5. Verifica:
   - Abre la URL del deployment y prueba `/login`, `/dashboard` y Settings.

Notas:
- Si el backend requiere `VITE_FRONTEND_URL`, define también la URL pública del deployment en el backend para los redirects de OAuth.
- Asegúrate de que CORS y cookies (`credentials: 'include'`) estén correctamente configurados en producción.

## Notas
- Sin dependencias innecesarias: se incluye lo mínimo para UX y pruebas.
- Tailwind minimal: contenedor, cards, inputs, botones.