# CWS Media & Information Hub

Staff-facing prototype for discovering authorised CWS wildlife media and institutional information. Google Drive remains the source of original files; the Hub stores searchable metadata and references to the originals.

## Repository status

- Backend: FastAPI application in `backend/`.
- Database: PostgreSQL via SQLAlchemy.
- Drive integration: metadata scanning and index refresh; original Drive files are not moved, copied, renamed, or deleted.
- Frontend: the updated React/Vite frontend package is **not yet committed** to this repository. Do not assume the website is ready to run until that source is integrated and its production build passes.
- TS2822 demo instructions: `docs/TS2822_ADD_REFRESH_DEMO.md`.

## Backend setup

Requirements: Python 3.12, PostgreSQL, and authorised Google Drive API access for live indexing.

1. Create and activate a virtual environment.
2. Install dependencies:

   ```bash
   pip install -r requirements.txt
   ```

3. Create a local `.env` file in `backend/` (never commit it) with at least:

   ```dotenv
   SECRET_KEY=<a-long-random-secret-at-least-32-characters>
   DATABASE_URL=<your-SQLAlchemy-PostgreSQL-connection-string>
   GOOGLE_DRIVE_ROOT_FOLDER_ID=<authorised-folder-id>
   GOOGLE_APPLICATION_CREDENTIALS=<path-to-private-service-account-file>
   ```

   Keep service-account JSON, passwords, tokens, and all credentials outside Git.

4. From the `backend/` directory, start the API:

   ```bash
   python -m uvicorn app.main:app --reload
   ```

5. Check `http://127.0.0.1:8000/health` and open `http://127.0.0.1:8000/docs`.

Database schema setup must follow the project's database/migration configuration before first use. Do not use a production database for local experiments.

## TS2822 — Add and refresh new material

Follow `docs/TS2822_ADD_REFRESH_DEMO.md`. The live demonstration requires an authorised Drive folder, configured service-account access, a safe sample file, and a user who has permission to that original Drive item. A successful code-level test is not proof that the live Drive workflow or a deployed website has been verified.

Newly indexed material must remain pending until reviewed. Drive sharing permission is not copyright or usage approval.

## Frontend and deployment

The frontend must be integrated from the separately supplied React/Vite package. Configure its API base URL to the deployed FastAPI origin, add the exact deployed frontend origin to backend CORS configuration, and host the frontend, API, and database. No public demo URL is claimed until deployment and end-to-end checks have actually passed.
