"""FastAPI application entry point"""
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from bot.database.db import init_db
import logging
import sys

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    stream=sys.stdout
)
logger = logging.getLogger(__name__)

@asynccontextmanager
async def lifespan(app: FastAPI):
    """Lifespan context manager for startup and shutdown events"""
    try:
        logger.info("[v0] Initializing database...")
        await init_db()
        logger.info("[v0] Database initialized successfully")
    except Exception as e:
        logger.error(f"[v0] Error initializing database: {e}", exc_info=True)
        raise
    yield
    logger.info("[v0] Application shutting down")


# Create FastAPI app with lifespan
app = FastAPI(
    title="PreTest Bot API",
    description="REST API for PreTest Bot database models",
    version="2.0.0",
    lifespan=lifespan
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Root endpoint
@app.get("/")
async def root():
    """Root endpoint - returns API info"""
    logger.info("[v0] Root endpoint accessed")
    return {
        "name": "PreTest Bot API",
        "version": "2.0.0",
        "description": "REST API for PreTest Bot with Auth, Payments, Chat & Admin",
        "status": "running",
        "endpoints": {
            "auth": "/auth",
            "users": "/users",
            "payments": "/payments",
            "support": "/support",
            "admin": "/admin",
            "channel_access": "/channel-access",
            "operators": "/operators",
            "docs": "/docs",
            "health": "/health"
        }
    }


# Health check endpoint
@app.get("/health")
async def health_check():
    """Health check endpoint"""
    logger.info("[v0] Health check endpoint accessed")
    return {"status": "ok", "message": "API is running"}


try:
    from bot.api.endpoints import users_router, channel_access_router, operators_router
    from bot.api.endpoints.auth import router as auth_router
    from bot.api.endpoints.payments import router as payments_router
    from bot.api.endpoints.support import router as support_router
    from bot.api.endpoints.admin import router as admin_router
    
    logger.info("[v0] Successfully imported all routers")

    app.include_router(auth_router)
    logger.info("[v0] Included auth router")
    
    app.include_router(users_router)
    logger.info("[v0] Included users router")

    app.include_router(channel_access_router)
    logger.info("[v0] Included channel access router")

    app.include_router(operators_router)
    logger.info("[v0] Included operators router")
    
    app.include_router(payments_router)
    logger.info("[v0] Included payments router")
    
    app.include_router(support_router)
    logger.info("[v0] Included support router")
    
    app.include_router(admin_router)
    logger.info("[v0] Included admin router")
    
except Exception as e:
    logger.error(f"[v0] Error importing or including routers: {e}", exc_info=True)
    raise


if __name__ == "__main__":
    import uvicorn
    logger.info("[v0] Starting FastAPI server on http://127.0.0.1:8000")
    logger.info("[v0] Swagger UI available at http://127.0.0.1:8000/docs")
    uvicorn.run(
        "bot.api.main:app",
        host="127.0.0.1",
        port=8000,
        reload=True
    )
