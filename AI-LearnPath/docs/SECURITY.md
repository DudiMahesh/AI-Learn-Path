# Security & Data Protection Policy

## 1. Authentication & Session Management
- **Password Hashing:** All user passwords are hashed with `bcrypt` (`bcrypt.hashpw` with per-user random salt).
- **JWT Tokens:**
  - Access tokens expire after `JWT_ACCESS_HOURS` (default `24` hours).
  - Refresh tokens (`POST /api/auth/refresh`) expire after `JWT_REFRESH_DAYS` (default `30` days).
- **Strict Auth Mode:** Set `STRICT_AUTH_ENABLED=True` in production to enforce strict credential verification without auto-registration or password fallback.
- **Rate Limiting:** Enable `AUTH_RATE_LIMIT_ENABLED=True` (`AUTH_RATE_LIMIT_PER_MIN=20`) to protect `/api/auth/login` and `/api/auth/register` against brute-force attempts.

## 2. Authorization & Role-Based Access Control (RBAC)
- Roles: `student`, `admin`, `super_admin`.
- All `/api/admin/*` and `/api/rag/documents/*` endpoints require `@require_admin` (`admin` or `super_admin`). Students receive `403 Forbidden`.
- Super-admin-only operations require `@require_super_admin`.

## 3. Transport, CORS, and Error Handling
- **CORS:** In production (`FLASK_ENV=production`), set `CORS_ORIGINS` to the exact Vercel frontend origin(s). Never leave `*` in production.
- **Debug Mode:** `FLASK_DEBUG` defaults to `False` outside `FLASK_ENV=development`.
- **Consistent JSON Errors:** All 400/401/403/404/405/429/500 errors return `{"success": false, "message": "..."}` without stack traces.
- **Structured Logging:** Every request receives an `X-Request-ID` correlation header logged in JSON format.

## 4. Data Protection, Retention & Deletion
- **Secrets:** API keys (`XAI_API_KEY`, `JWT_SECRET`, `DATABASE_URL`) are read exclusively from environment variables and never committed or logged.
- **Data Minimization:** ML export scripts (`ml/export_real_data.py`) strip all personal identifiers (`name`, `email`, `user_id`) before generating training CSVs.
- **Retention & Right to Erasure:** Users may delete their account and all associated learning paths, assessment attempts, skills, activities, and RAG conversations at any time via `DELETE /api/profile/me` (authenticated).
