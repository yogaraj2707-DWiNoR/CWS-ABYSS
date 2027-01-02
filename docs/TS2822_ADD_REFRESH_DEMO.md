# TS2822 — Demonstrate adding new material

## Purpose

This workflow demonstrates that a new item already stored in an authorised Google Drive folder can be discovered by the Hub after a refresh. The Hub indexes metadata and a reference to the Drive file; it does not move, rename, copy, or delete the original.

## Preconditions

- The backend is running with its database configured.
- `GOOGLE_DRIVE_ROOT_FOLDER_ID` points to the authorised sample folder.
- Google Drive service-account credentials can read the folder and the safe sample file.
- The demonstration user is active and has their Google account email recorded in `users.google_email`.
- The demonstration user has at least reader access to the sample file in Drive.
- The sample is cleared for demonstration use. Drive access does not itself grant copyright or reuse permission.

## Demonstration steps

1. Place a safe sample image or video in the authorised Drive folder. Keep a note of its existing Drive URL and file ID. Do not upload it to the Hub or move it.
2. Sign in as an administrator.
3. Call `POST /api/admin/sync` (Bearer token required). This scans the configured Drive folder and upserts media/document metadata by Google Drive file ID.
4. Confirm the response reports `success: true`, `status.status: COMPLETED`, and an incremented `indexed_media` or `indexed_documents` count.
5. Call `GET /api/search/?query=<distinctive filename>&search_type=media` as a user whose Google email is recorded and who has Drive permission to the file.
6. Confirm the result contains the same Drive file ID and original `google_drive_url`. Open that URL to confirm it still points to the original Drive item.
7. Confirm `usage_rights` remains `not_recorded` until CWS rights information is supplied and reviewed. The record's `verification_status` remains `pending`; do not describe this as approved for reuse.
8. Repeat the refresh. The same Drive file ID should update the existing index record rather than create a duplicate.

## Access and rights safeguards

- Search and media list/detail endpoints fail closed: a result is returned only when the signed-in user's Google email matches a permission returned by Google Drive.
- A missing Google email or failed Drive permission lookup does not grant access.
- Drive reader/writer access is not treated as copyright or usage approval.
- Newly indexed media records are marked `verification_status: pending` and `usage_rights: not_recorded`.
- Existing curated rights fields are not overwritten during a refresh.
- The sync implementation uses Drive metadata and IDs only. It does not download, move, copy, rename, or delete original Drive files.

## API routes

- `POST /api/admin/sync` — administrator-only scan and index refresh.
- `GET /api/admin/sync/status` — administrator-only latest refresh status.
- `GET /api/search/?query=...&search_type=media` — authenticated search, filtered by current Drive access.
- `GET /api/media/` and `GET /api/media/search` — media browse/search, filtered by current Drive access.

## Configuration and evidence limitations

A real end-to-end demonstration requires the CWS-authorised Drive folder, service-account credentials, a sample file with its Drive permissions, and a signed-in user with a matching Google email. These private credentials and sample-file permissions cannot be created from repository code. Do not publish service-account keys, bearer tokens, private sample links, or screenshots containing personal information.

The refresh currently indexes Drive metadata for documents but does not extract their content as part of this refresh operation. This task's media demonstration should therefore use a safe image or video with a distinctive filename. A document-content indexing demonstration needs a separate extraction workflow.
