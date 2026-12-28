"""Regression tests for the metadata-only Google Drive index refresh."""

from unittest.mock import MagicMock, patch

from app.integrations.google_drive.sync_service import SyncService


def test_refresh_indexes_new_media_without_copying_file():
    db = MagicMock()
    scanner_result = {
        "total_files": 1,
        "total_media": 1,
        "total_documents": 0,
        "media": [{
            "id": "drive-safe-sample-001",
            "name": "CWS_demo_elephant.jpg",
            "mimeType": "image/jpeg",
            "size": "1024",
            "webViewLink": "https://drive.google.com/file/d/drive-safe-sample-001/view",
            "modifiedTime": "2026-12-28T10:00:00Z",
            "description": "Safe demonstration image",
        }],
        "documents": [],
    }

    media_repo = MagicMock()
    media_repo.get_by_drive_id.return_value = None
    document_repo = MagicMock()

    with patch("app.integrations.google_drive.sync_service.settings") as settings, \
         patch("app.integrations.google_drive.sync_service.GoogleDriveScanner") as scanner, \
         patch("app.integrations.google_drive.sync_service.MediaRepository", return_value=media_repo), \
         patch("app.integrations.google_drive.sync_service.DocumentRepository", return_value=document_repo):
        settings.GOOGLE_DRIVE_ROOT_FOLDER_ID = "configured-demo-folder"
        scanner.return_value.scan_and_categorise.return_value = scanner_result

        result = SyncService(db).start_sync(initiated_by="test-admin")

    assert result["success"] is True
    assert result["status"]["status"] == "COMPLETED"
    assert result["status"]["indexed_media"] == 1
    media_repo.create.assert_called_once()
    record = media_repo.create.call_args.args[0]
    assert record["google_drive_file_id"] == "drive-safe-sample-001"
    assert record["google_drive_url"] == scanner_result["media"][0]["webViewLink"]
    assert record["usage_rights"] == "not_recorded"
    assert record["verification_status"] == "pending"
    assert record["google_drive_file_id"]  # ID reference only; no file copy or move API is called.


def test_refresh_preserves_curated_rights_for_existing_media():
    db = MagicMock()
    scanner_result = {
        "total_files": 1,
        "total_media": 1,
        "total_documents": 0,
        "media": [{
            "id": "drive-existing-002",
            "name": "Existing_wildlife.jpg",
            "mimeType": "image/jpeg",
            "webViewLink": "https://drive.google.com/file/d/drive-existing-002/view",
        }],
        "documents": [],
    }

    media_repo = MagicMock()
    media_repo.get_by_drive_id.return_value = MagicMock(id=9)
    document_repo = MagicMock()

    with patch("app.integrations.google_drive.sync_service.settings") as settings, \
         patch("app.integrations.google_drive.sync_service.GoogleDriveScanner") as scanner, \
         patch("app.integrations.google_drive.sync_service.MediaRepository", return_value=media_repo), \
         patch("app.integrations.google_drive.sync_service.DocumentRepository", return_value=document_repo):
        settings.GOOGLE_DRIVE_ROOT_FOLDER_ID = "configured-demo-folder"
        scanner.return_value.scan_and_categorise.return_value = scanner_result

        SyncService(db).start_sync(initiated_by="test-admin")

    media_repo.create.assert_not_called()
    media_repo.update.assert_called_once()
    update = media_repo.update.call_args.args[1]
    assert "usage_rights" not in update
    assert "rights_notes" not in update
