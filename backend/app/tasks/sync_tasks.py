"""
Sync Tasks

Handles background synchronisation of Google Drive files.

These functions are designed to work with FastAPI BackgroundTasks.
Google Drive remains the original storage location.
"""

import logging
from datetime import datetime, timezone
from typing import Any, Callable, Dict, Optional


logger = logging.getLogger(__name__)


class SyncTaskManager:
    """Manages Google Drive synchronisation tasks."""

    def __init__(self):
        self.status: Dict[str, Dict[str, Any]] = {}

    def update_status(
        self,
        task_id: str,
        status: str,
        details: Optional[Dict[str, Any]] = None,
    ) -> None:
        """Update the status of a synchronisation task."""

        self.status[task_id] = {
            "task_id": task_id,
            "status": status,
            "updated_at": datetime.now(timezone.utc).isoformat(),
            "details": details or {},
        }

    def get_status(self, task_id: str) -> Optional[Dict[str, Any]]:
        """Retrieve the status of a synchronisation task."""

        return self.status.get(task_id)


# In-memory status manager.
# Replace with database-backed task tracking for production.
sync_manager = SyncTaskManager()


def run_drive_sync(
    task_id: str,
    sync_function: Callable[..., Any],
    *args: Any,
    **kwargs: Any,
) -> Dict[str, Any]:
    """
    Execute a Google Drive synchronisation function.

    Args:
        task_id: Unique identifier for this task.
        sync_function: Synchronisation function to execute.
        args: Positional arguments for the function.
        kwargs: Keyword arguments for the function.

    Returns:
        Synchronisation result.
    """

    logger.info("Starting Google Drive sync: %s", task_id)

    sync_manager.update_status(
        task_id,
        "running",
    )

    try:
        result = sync_function(*args, **kwargs)

        summary = {
            "result": result,
            "completed_at": datetime.now(timezone.utc).isoformat(),
        }

        sync_manager.update_status(
            task_id,
            "completed",
            summary,
        )

        logger.info("Google Drive sync completed: %s", task_id)

        return {
            "task_id": task_id,
            "status": "completed",
            "details": summary,
        }

    except Exception as exc:

        logger.exception(
            "Google Drive sync failed: %s",
            task_id,
        )

        error_details = {
            "error": str(exc),
            "failed_at": datetime.now(timezone.utc).isoformat(),
        }

        sync_manager.update_status(
            task_id,
            "failed",
            error_details,
        )

        return {
            "task_id": task_id,
            "status": "failed",
            "details": error_details,
        }


def get_sync_status(task_id: str) -> Optional[Dict[str, Any]]:
    """Get the current status of a sync task."""

    return sync_manager.get_status(task_id)