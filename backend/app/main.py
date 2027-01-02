"""
CWS Media & Information Hub
Main FastAPI application.
"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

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

setup_logging()

app = FastAPI(
    title="CWS Media & Information Hub",
    description="Internal wildlife media and institutional information retrieval platform.",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
    openapi_url="/openapi.json",
)

# Local Vite development origins. Add the exact deployed frontend origin
# here (or move this list to environment configuration) before deployment.
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

register_exception_handlers(app)

app.include_router(auth.router, prefix="/api")
app.include_router(media.router, prefix="/api")
app.include_router(information.router, prefix="/api")
app.include_router(search.router, prefix="/api")
app.include_router(collections.router, prefix="/api")
app.include_router(dashboard.router, prefix="/api")
app.include_router(admin.router, prefix="/api")


@app.get("/")
def root():
    return {"message": "CWS Media & Information Hub API is running."}


@app.get("/health")
def health_check():
    return {"status": "healthy"}
