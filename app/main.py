import os
import logging
from contextlib import asynccontextmanager
from fastapi import FastAPI, Request, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse, FileResponse
from fastapi.staticfiles import StaticFiles
from fastapi.exceptions import RequestValidationError

from app.core.config import settings
from app.database.database import engine, Base
import app.models  # Import all models to ensure metadata registration
from app.routers import (
    auth_router,
    income_router,
    expense_router,
    emi_router,
    dashboard_router,
    reports_router,
)
from app.routers.daily_record import router as daily_record_router

# Setup logging
logging.basicConfig(
    level=logging.INFO if settings.DEBUG else logging.WARNING,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
)
logger = logging.getLogger("porter_tracker")


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup: Ensure database tables are created
    logger.info("Initializing database tables...")
    try:
        Base.metadata.create_all(bind=engine)
        logger.info("Database tables initialized successfully.")
    except Exception as e:
        logger.warning(f"Could not automatically create tables at startup: {e}")
    yield
    # Shutdown
    logger.info("Shutting down Porter Tracker API...")


app = FastAPI(
    title="Porter Income & Expense Tracker API",
    description="""
# 🚚 Porter Income & Expense Tracker API

A production-ready REST API for Porter drivers and delivery partners to track:
- **Daily Porter Earnings** (Manual entry per day/trip)
- **Daily Expenses** (Chai Nasto, Petrol, Other)
- **Payment Sources & Methods** (Porter Cash, Porter Online, GPay, BharatPe)
- **EMI Payments** (GPay EMI, BharatPe EMI)
- **Financial Analytics & Balances** (Total Income, Total Expenses, Total EMI, Net Earnings, Cash/Online Balances)
- **Reporting & Exports** (Excel .xlsx & PDF .pdf)

---
### 🔐 Authentication Flow:
1. **Register** (`POST /auth/register`) -> Generates 6-digit OTP
2. **Verify OTP** (`POST /auth/verify-otp`) -> Activates account & returns JWT Bearer Token
3. **Login** (`POST /auth/login`) -> Returns JWT Bearer Token
4. Click the **Authorize** button on top right to authenticate in Swagger UI.
    """,
    version="1.0.0",
    lifespan=lifespan,
    docs_url="/docs",
    redoc_url="/redoc",
)

# CORS Middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Global validation error handler
@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError):
    return JSONResponse(
        status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
        content={"detail": exc.errors(), "message": "Input validation error"},
    )

# Static files setup
static_dir = os.path.join(os.path.dirname(__file__), "static")
if os.path.exists(static_dir):
    app.mount("/static", StaticFiles(directory=static_dir), name="static")


# Serve Frontend Web App at root / and /index.html
@app.get("/", tags=["Frontend"])
@app.get("/index.html", tags=["Frontend"])
async def serve_frontend():
    index_file = os.path.join(static_dir, "index.html")
    if os.path.exists(index_file):
        return FileResponse(index_file)
    return {
        "status": "healthy",
        "app": settings.APP_NAME,
        "version": "1.0.0",
        "docs_url": "/docs",
    }


from starlette.exceptions import HTTPException as StarletteHTTPException

@app.exception_handler(StarletteHTTPException)
async def custom_http_exception_handler(request: Request, exc: StarletteHTTPException):
    if exc.status_code == status.HTTP_404_NOT_FOUND:
        path = request.url.path
        # For API endpoints or static assets, return standard 404 JSON
        if any(path.startswith(prefix) for prefix in ["/auth", "/income", "/expense", "/emi", "/dashboard", "/reports", "/records", "/api", "/static", "/docs", "/openapi.json", "/redoc"]):
            return JSONResponse(
                status_code=status.HTTP_404_NOT_FOUND,
                content={"detail": "Not Found"},
            )
        # Fallback to frontend index.html for UI navigation
        index_file = os.path.join(static_dir, "index.html")
        if os.path.exists(index_file):
            return FileResponse(index_file)
    return JSONResponse(
        status_code=exc.status_code,
        content={"detail": exc.detail},
    )


@app.get("/api/health", tags=["Health"])
def health_check():
    """Health check endpoint."""
    return {
        "status": "healthy",
        "app": settings.APP_NAME,
        "version": "1.0.0",
        "environment": settings.APP_ENV,
        "docs_url": "/docs",
    }


# Include API Routers
app.include_router(auth_router)
app.include_router(daily_record_router)
app.include_router(income_router)
app.include_router(expense_router)
app.include_router(emi_router)
app.include_router(dashboard_router)
app.include_router(reports_router)
