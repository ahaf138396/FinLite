# FinLite

A production-grade FastAPI backend for Iranian accounting focused on service companies and startups.

## Features
- JWT authentication with access and refresh tokens
- Role-based authorization (admin, accountant, viewer)
- Double-entry accounting, fiscal years, and chart of accounts seeding
- Sales, purchases, treasury, inventory, payroll, fixed assets, and reporting modules
- Structured logging, CORS, security headers, and rate limiting
- Alembic migrations and automatic table creation on startup

## Getting Started
1. Create and populate a `.env` file from `.env.example`.
2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
3. Run database migrations or rely on auto-sync:
   ```bash
   alembic upgrade head  # optional when using migrations
   ```
4. Start the API:
   ```bash
   uvicorn app.main:app --reload
   ```

### Environment
Key variables (see `.env.example`):
- `DATABASE_URL` PostgreSQL URI (asyncpg driver)
- `JWT_SECRET_KEY` / `JWT_REFRESH_SECRET_KEY`
- `ACCESS_TOKEN_EXPIRE_MINUTES` / `REFRESH_TOKEN_EXPIRE_MINUTES`
- `PASSWORD_SALT` / `PASSWORD_HASH_SCHEME` (defaults to argon2)

Password hashing is limited to Argon2 variants for safety. If `PASSWORD_HASH_SCHEME` is set to anything else, the application will abort during startup to prevent falling back to weaker algorithms like bcrypt.
- Ensure an Argon2 backend is installed (e.g. `pip install "passlib[argon2]"` or `pip install argon2-cffi`) especially on Windows, otherwise startup will fail with a clear error about the missing backend.
- `RATE_LIMIT_PER_MINUTE`, `CORS_ORIGINS`, `DEFAULT_VAT_PERCENT`

## Testing
```bash
pytest
```

## API Docs
OpenAPI/Swagger UI available at `/docs` and ReDoc at `/redoc` when the server is running.

## Backup & Restore
Use `/system/backup` (admin) to create a JSON snapshot and `/system/restore` to restore settings/audit logs.
