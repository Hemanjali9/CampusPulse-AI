# CampusPulse AI Backend

Phase 1 is a Flask backend with in-memory repositories. MongoDB and frontend development are intentionally out of scope.

## Setup (Windows PowerShell)

```powershell
cd backend
py -3.11 -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item .env.example .env
python run.py
```

Set `FLASK_ENV=development`, JWT secrets, and optionally `AI_MODE=groq` plus `GROQ_API_KEY`. In-memory data resets when the server restarts.

For a secure administrator bootstrap, set `ADMIN_EMAIL` and `ADMIN_PASSWORD` before starting; the public API never creates administrators.

### Google sign-in configuration

Set `GOOGLE_CLIENT_ID` to the Google OAuth **Web application** client ID used by the frontend. Optionally set `GOOGLE_ALLOWED_EMAIL_DOMAINS` to a comma-separated list such as `college.edu`. The backend verifies Google ID tokens and only authenticates an existing active CampusPulse account with the same verified email; it does not provision accounts or roles.

In Google Cloud Console, configure the OAuth consent screen and create a Web application OAuth client. Add `http://localhost:5173` and the production frontend's exact HTTPS origin to **Authorized JavaScript origins**. Configure the client ID in `frontend/.env.local` as `VITE_GOOGLE_CLIENT_ID` and in `backend/.env` as `GOOGLE_CLIENT_ID`. No Google client secret is needed by this ID-token sign-in flow. Never expose a client secret in frontend code, and use HTTPS in production.

## Tests

```powershell
pytest -q
```

## API

- Base URL: `http://localhost:5000/api`
- Interactive docs: `http://localhost:5000/api/docs`
- Health: `http://localhost:5000/health`

JWT access tokens are sent as `Authorization: Bearer <access_token>`. Refresh tokens are used only with `POST /api/auth/refresh`.
Google sign-in: `POST /api/auth/google` with JSON body `{"credential":"<Google ID token>"}`. The response has the same access token, refresh token, and user shape as password login.

Role permissions: students own their complaints, staff manage assigned work, and administrators manage users, departments, assignments, escalations, and analytics.

## Architecture

The backend uses Flask blueprints, controllers/services, repository interfaces, in-memory stores, Pydantic validation, JWT middleware, and a LangGraph-inspired mock/Groq AI orchestration. Mock mode is explicit in every AI result.
