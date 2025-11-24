import asyncio
import logging
import time
from contextlib import asynccontextmanager
from datetime import datetime, timedelta
from typing import Callable

from fastapi import FastAPI, Request, Response
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.core.config import settings
from app.db import base as models  # noqa: F401
from app.db.base_class import Base
from app.db.session import engine, AsyncSessionLocal
from app.models.accounting import Account
from app.routers import auth, accounting, treasury, sales, purchases, inventory, payroll, assets, reports, system

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(name)s %(message)s",
)
logger = logging.getLogger("finlite")


@asynccontextmanager
async def lifespan(_: FastAPI):
    await init_models()
    yield


app = FastAPI(title=settings.app_name, lifespan=lifespan)

allowed_origins = settings.cors_origins.split(",") if settings.cors_origins else ["*"]
app.add_middleware(
    CORSMiddleware,
    allow_origins=allowed_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

rate_limit_store: dict[str, list[float]] = {}


@app.middleware("http")
async def security_headers(request: Request, call_next: Callable):
    response: Response = await call_next(request)
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["X-Frame-Options"] = "DENY"
    response.headers["X-XSS-Protection"] = "1; mode=block"
    return response


@app.middleware("http")
async def rate_limiter(request: Request, call_next: Callable):
    identifier = request.client.host
    window = 60
    max_requests = settings.rate_limit_per_minute
    now = time.time()
    timestamps = [t for t in rate_limit_store.get(identifier, []) if now - t < window]
    timestamps.append(now)
    rate_limit_store[identifier] = timestamps
    if len(timestamps) > max_requests:
        return Response(status_code=429, content="Rate limit exceeded")
    return await call_next(request)


@app.middleware("http")
async def logging_middleware(request: Request, call_next: Callable):
    start = time.time()
    response = await call_next(request)
    process_time = (time.time() - start) * 1000
    logger.info(
        "request",
        extra={"method": request.method, "path": request.url.path, "status": response.status_code, "duration_ms": process_time},
    )
    return response


app.include_router(auth.router)
app.include_router(accounting.router)
app.include_router(treasury.router)
app.include_router(sales.router)
app.include_router(purchases.router)
app.include_router(inventory.router)
app.include_router(payroll.router)
app.include_router(assets.router)
app.include_router(reports.router)
app.include_router(system.router)


async def init_models():
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    await seed_chart_of_accounts()
    await ensure_default_fiscal_year()


async def seed_chart_of_accounts():
    async with AsyncSessionLocal() as session:
        default_accounts = [
            {"code": "1000", "name": "Cash", "type": "asset"},
            {"code": "1100", "name": "Accounts Receivable", "type": "asset"},
            {"code": "1700", "name": "Accumulated Depreciation", "type": "asset"},
            {"code": "2400", "name": "VAT Payable", "type": "liability"},
            {"code": "2401", "name": "Tax Payable", "type": "liability"},
            {"code": "2402", "name": "Insurance Payable", "type": "liability"},
            {"code": "4100", "name": "Service Revenue", "type": "revenue"},
            {"code": "5100", "name": "Salaries Expense", "type": "expense"},
            {"code": "5200", "name": "Depreciation Expense", "type": "expense"},
        ]
        for acc in default_accounts:
            result = await session.execute(select(Account).where(Account.code == acc["code"]))
            if not result.scalar_one_or_none():
                session.add(Account(**acc))
        await session.commit()


async def ensure_default_fiscal_year():
    from app.models.accounting import FiscalYear
    from datetime import datetime, timedelta

    async with AsyncSessionLocal() as session:
        result = await session.execute(select(FiscalYear).where(FiscalYear.id == 1))
        fy = result.scalar_one_or_none()
        if not fy:
            fy = FiscalYear(
                id=1,
                name="Default Year",
                start_date=datetime.utcnow() - timedelta(days=30),
                end_date=datetime.utcnow() + timedelta(days=335),
                closed=False,
            )
            session.add(fy)
            await session.commit()


@app.get("/")
async def root():
    return {"message": "FinLite backend ready"}
