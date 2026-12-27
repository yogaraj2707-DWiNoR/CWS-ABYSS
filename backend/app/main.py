
"""
CWS Media & Information Hub
Main FastAPI application.
"""

from fastapi import FastAPI

from app.api.routes import (
    auth,
    media,
    information,
    search,
    collections,
    dashboard,
    admin,
)

from app.core.logging import setup_logging
from app.core.exceptions import register_exception_handlers

# Import models so SQLAlchemy can register them.
import app.models.user
import app.models.collection
import app.models.document
import app.models.media
import app.models.metadata
import app.models.audit_log


# Configure logging
setup_logging()


# Create FastAPI application
app = FastAPI(
    title="CWS Media & Information Hub",
    description=(
        "Internal wildlife media and institutional "
        "information retrieval platform."
    ),
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
    openapi_url="/openapi.json",
)


# Register exception handlers
register_exception_handlers(app)


# Register API routers
app.include_router(auth.router, prefix="/api")
app.include_router(media.router, prefix="/api")
app.include_router(information.router, prefix="/api")
app.include_router(search.router, prefix="/api")
app.include_router(collections.router, prefix="/api")
app.include_router(dashboard.router, prefix="/api")
app.include_router(admin.router, prefix="/api")


# Root endpoint
@app.get("/")
def root():
    return {
        "message": "CWS Media & Information Hub API is running."
    }


# Health check endpoint
@app.get("/health")
def health_check():
    return {
        "status": "healthy"
    }
