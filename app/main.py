from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.trustedhost import TrustedHostMiddleware
from fastapi.responses import JSONResponse
from slowapi import Limiter, _rate_limit_exceeded_handler
from slowapi.util import get_remote_address
from slowapi.errors import RateLimitExceeded
import time

from app.config import settings
from app.routers import (
    auth, users, products, orders, cart,
    categories, reviews, payments, discounts, webhooks, admin
)

limiter = Limiter(key_func=get_remote_address)

app = FastAPI(
    title=settings.APP_NAME,
    description="REST API Backend for Shopify-like E-Commerce Platform",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
    openapi_url="/openapi.json",
)

# ── Rate Limiting ─────────────────────────────────────────────────────────────
app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)

# ── CORS ──────────────────────────────────────────────────────────────────────
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ── Request Timing Middleware ─────────────────────────────────────────────────
@app.middleware("http")
async def add_process_time_header(request: Request, call_next):
    start = time.time()
    response = await call_next(request)
    response.headers["X-Process-Time"] = str(time.time() - start)
    return response

# ── Routers ───────────────────────────────────────────────────────────────────
PREFIX = settings.API_V1_PREFIX

app.include_router(auth.router,       prefix=f"{PREFIX}/auth",       tags=["Auth"])
app.include_router(users.router,      prefix=f"{PREFIX}/users",      tags=["Users"])
app.include_router(products.router,   prefix=f"{PREFIX}/products",   tags=["Products"])
app.include_router(categories.router, prefix=f"{PREFIX}/categories", tags=["Categories"])
app.include_router(cart.router,       prefix=f"{PREFIX}/cart",       tags=["Cart"])
app.include_router(orders.router,     prefix=f"{PREFIX}/orders",     tags=["Orders"])
app.include_router(payments.router,   prefix=f"{PREFIX}/payments",   tags=["Payments"])
app.include_router(reviews.router,    prefix=f"{PREFIX}/reviews",    tags=["Reviews"])
app.include_router(discounts.router,  prefix=f"{PREFIX}/discounts",  tags=["Discounts"])
app.include_router(webhooks.router,   prefix=f"{PREFIX}/webhooks",   tags=["Webhooks"])
app.include_router(admin.router,      prefix=f"{PREFIX}/admin",      tags=["Admin"])

# ── Health Check ──────────────────────────────────────────────────────────────
@app.get("/health", tags=["Health"])
async def health_check():
    return {"status": "healthy", "app": settings.APP_NAME, "version": "1.0.0"}
