# CampusPulse AI Frontend

React/Vite frontend for the CampusPulse AI Flask backend.

## Setup

```powershell
cd frontend
npm install
Copy-Item .env.example .env.local
npm run dev
```

The frontend runs at `http://localhost:5173` by default.

## Environment

- `VITE_API_BASE_URL`: Flask API base URL. Default: `http://localhost:5000/api`
- `VITE_USE_MOCK_DATA`: Set `true` for centralized development mock data; set `false` for real Flask APIs.
- `VITE_GOOGLE_CLIENT_ID`: Public Google OAuth Web client ID used by Google Identity Services. Leave empty to disable Google sign-in.

Production builds must use `VITE_USE_MOCK_DATA=false`.

## Google sign-in setup

1. In Google Cloud Console, create or select a project and configure the OAuth consent screen.
2. Create an OAuth client ID with application type **Web application**.
3. Add `http://localhost:5173` under **Authorized JavaScript origins** for local development and add the exact HTTPS production frontend origin for deployment.
4. Put the Web client ID in `VITE_GOOGLE_CLIENT_ID` in your local `.env.local`; never put a client secret in frontend configuration.
5. Set the same client ID as `GOOGLE_CLIENT_ID` in the backend `.env`. Optionally set `GOOGLE_ALLOWED_EMAIL_DOMAINS` to a comma-separated domain allowlist (for example `college.edu`).
6. Use HTTPS for the production frontend and backend.

Google sign-in verifies a credential and matches it to an existing active CampusPulse account. It does not create accounts or grant roles. Staff and administrator accounts must already be provisioned by an administrator.

## Mock mode

Set `VITE_USE_MOCK_DATA=true` and restart Vite. Demo login role mapping:

- `student@college.edu`
- `staff@college.edu`
- `admin@college.edu`

Mock login does not bypass real authentication. It is only enabled in frontend mock mode.

## Commands

```powershell
npm run dev
npm run build
npm run lint
```
