from app.routers.auth import router as auth_router
from app.routers.income import router as income_router
from app.routers.expense import router as expense_router
from app.routers.emi import router as emi_router
from app.routers.dashboard import router as dashboard_router
from app.routers.reports import router as reports_router

__all__ = [
    "auth_router",
    "income_router",
    "expense_router",
    "emi_router",
    "dashboard_router",
    "reports_router",
]
