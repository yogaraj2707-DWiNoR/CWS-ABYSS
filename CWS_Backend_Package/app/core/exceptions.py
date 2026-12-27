"""
CWS Media & Information Hub
File: exceptions.py

Centralised application exceptions and handlers.
"""

import logging

from fastapi import (
    FastAPI,
    Request,
    HTTPException,
    status
)

from fastapi.responses import JSONResponse


logger = logging.getLogger(__name__)


# -----------------------------------------
# BASE APPLICATION EXCEPTION
# -----------------------------------------

class CWSException(Exception):
    """
    Base exception for the CWS application.
    """

    def __init__(
        self,
        message: str,
        status_code: int = 500
    ):

        self.message = message

        self.status_code = status_code

        super().__init__(message)


# -----------------------------------------
# RESOURCE NOT FOUND
# -----------------------------------------

class ResourceNotFoundException(CWSException):

    def __init__(
        self,
        message: str = "Requested resource was not found."
    ):

        super().__init__(
            message,
            status_code=404
        )


# -----------------------------------------
# PERMISSION DENIED
# -----------------------------------------

class PermissionDeniedException(CWSException):

    def __init__(
        self,
        message: str = "Permission denied."
    ):

        super().__init__(
            message,
            status_code=403
        )


# -----------------------------------------
# VALIDATION FAILURE
# -----------------------------------------

class ValidationException(CWSException):

    def __init__(
        self,
        message: str = "Invalid input."
    ):

        super().__init__(
            message,
            status_code=400
        )


# -----------------------------------------
# DATABASE FAILURE
# -----------------------------------------

class DatabaseException(CWSException):

    def __init__(
        self,
        message: str = "A database operation failed."
    ):

        super().__init__(
            message,
            status_code=500
        )


# -----------------------------------------
# GOOGLE DRIVE FAILURE
# -----------------------------------------

class GoogleDriveException(CWSException):

    def __init__(
        self,
        message: str = "Google Drive operation failed."
    ):

        super().__init__(
            message,
            status_code=503
        )


# -----------------------------------------
# AI SERVICE FAILURE
# -----------------------------------------

class AIServiceException(CWSException):

    def __init__(
        self,
        message: str = "AI service is temporarily unavailable."
    ):

        super().__init__(
            message,
            status_code=503
        )


# -----------------------------------------
# CWS EXCEPTION HANDLER
# -----------------------------------------

async def cws_exception_handler(
    request: Request,
    exc: CWSException
):

    if exc.status_code >= 500:

        logger.error(
            "Application error on %s: %s",
            request.url.path,
            exc.message
        )

    return JSONResponse(

        status_code=exc.status_code,

        content={
            "success": False,
            "error": {
                "type": exc.__class__.__name__,
                "message": exc.message
            }
        }

    )


# -----------------------------------------
# GENERAL EXCEPTION HANDLER
# -----------------------------------------

async def general_exception_handler(
    request: Request,
    exc: Exception
):

    logger.exception(
        "Unexpected application error on %s",
        request.url.path
    )

    return JSONResponse(

        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,

        content={
            "success": False,
            "error": {
                "type": "InternalServerError",
                "message": "An unexpected server error occurred."
            }
        }

    )


# -----------------------------------------
# REGISTER EXCEPTION HANDLERS
# -----------------------------------------

def register_exception_handlers(app: FastAPI):
    """
    Register application-wide exception handlers.
    """

    app.add_exception_handler(
        CWSException,
        cws_exception_handler
    )

    app.add_exception_handler(
        Exception,
        general_exception_handler
    )