"""
CWS Media & Information Hub
File: logging.py

Centralised application logging.
"""

import logging
import os

from logging.handlers import RotatingFileHandler

from app.core.config import settings


def setup_logging():
    """
    Configure application-wide logging.
    """

    log_directory = "logs"

    os.makedirs(
        log_directory,
        exist_ok=True
    )

    log_level = getattr(
        logging,
        settings.LOG_LEVEL.upper(),
        logging.INFO
    )

    log_format = (
        "%(asctime)s | "
        "%(levelname)s | "
        "%(name)s | "
        "%(message)s"
    )

    formatter = logging.Formatter(log_format)

    # -------------------------------------
    # CONSOLE HANDLER
    # -------------------------------------

    console_handler = logging.StreamHandler()

    console_handler.setFormatter(formatter)

    # -------------------------------------
    # FILE HANDLER
    # -------------------------------------

    file_handler = RotatingFileHandler(

        filename=os.path.join(
            log_directory,
            "cws_application.log"
        ),

        maxBytes=5 * 1024 * 1024,

        backupCount=5,

        encoding="utf-8"

    )

    file_handler.setFormatter(formatter)

    # -------------------------------------
    # ROOT LOGGER
    # -------------------------------------

    root_logger = logging.getLogger()

    root_logger.setLevel(log_level)

    root_logger.handlers.clear()

    root_logger.addHandler(console_handler)

    root_logger.addHandler(file_handler)

    logging.getLogger("uvicorn.access").setLevel(
        logging.WARNING
    )


def get_logger(name: str) -> logging.Logger:
    """
    Return a named logger.
    """

    return logging.getLogger(name)