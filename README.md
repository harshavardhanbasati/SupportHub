# SupportHub

SupportHub is a full-stack customer support and helpdesk application for submitting, tracking, assigning, and resolving support tickets. It includes a public knowledge base and FAQ area, customer ticket workflows, agent tools, and administrator management.

## Features

- Customer registration and login with JWT authentication
- Ticket creation, filtering, assignment, status updates, messages, and attachments
- Agent and administrator role-based access
- Knowledge base categories and articles
- FAQ categories and published FAQs
- Dashboard summaries and audit history
- Responsive React interface

## Technology Stack

### Backend

- Python 3.14
- FastAPI
- SQLAlchemy
- Alembic
- PostgreSQL
- Pydantic Settings
- JWT authentication
- Bcrypt password hashing

### Frontend

- React 19
- TypeScript
- Vite
- React Router
- Tailwind CSS
- Lucide React

## Project Structure

```text
SupportHub/
├── Backend/
│   ├── app/
│   │   ├── core/
│   │   ├── db/
│   │   ├── models/
│   │   ├── routers/
│   │   ├── schemas/
│   │   ├── scripts/
│   │   ├── services/
│   │   └── main.py
│   ├── migrations/
│   ├── alembic.ini
│   ├── requirements.txt
│   └── render.yml
├── Frontend/
│   ├── src/
│   ├── index.html
│   ├── package.json
│   └── vite.config.ts
├── env/
└── .env
```

## Prerequisites

- Windows with PowerShell
- Python 3.14
- PostgreSQL
- Node.js and npm

## Environment Configuration

Create or update the root `.env` file. Do not commit real passwords or secret keys.

```dotenv
APP_NAME=SupportHub
ENVIRONMENT=development
API_V1_PREFIX=/api/v1

DATABASE_URL=postgresql://USERNAME:PASSWORD@localhost:5432/DATABASE_NAME
SECRET_KEY=replace-with-a-long-random-secret
ACCESS_TOKEN_EXPIRE_MINUTES=30

FRONTEND_URL=http://localhost:5173
CORS_ORIGINS=http://localhost:5173

MAX_UPLOAD_SIZE_MB=10
UPLOAD_DIR=uploads

# Optional Supabase attachment storage
SUPABASE_URL=
SUPABASE_SERVICE_ROLE_KEY=
SUPABASE_STORAGE_BUCKET=ticket-attachments

# Frontend API configuration
VITE_API_URL=http://localhost:8000/api/v1
```

Generate a strong JWT secret for `SECRET_KEY`, for example:

```powershell
python -c "import secrets; print(secrets.token_urlsafe(64))"
```

## Database Setup

Create a PostgreSQL database and set `DATABASE_URL` in `.env`.

Then apply the migrations:

```powershell
cd "C:\Application Development\UseCases\SupportHub\Backend"
..\env\Scripts\Activate.ps1
alembic upgrade head
```

To roll back one migration:

```powershell
alembic downgrade -1
```

## Create an Administrator Account

There are no preconfigured or bundled administrator credentials. Use the interactive administrator script:

```powershell
cd "C:\Application Development\UseCases\SupportHub\Backend"
..\env\Scripts\Activate.ps1
python -m app.scripts.create_admin
```

Enter:

- An administrator name
- A unique email address
- A password of at least 12 characters and no more than 72 UTF-8 bytes

The account is created with the `admin` role and is active immediately. Sign in through the frontend at `/login`.

## Run the Backend

```powershell
cd "C:\Application Development\UseCases\SupportHub\Backend"
..\env\Scripts\Activate.ps1
uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

Backend URLs:

- API documentation: http://127.0.0.1:8000/docs
- Health check: http://127.0.0.1:8000/health
- Database health: http://127.0.0.1:8000/health/db

## Run the Frontend

```powershell
cd "C:\Application Development\UseCases\SupportHub\Frontend"
npm install
npm run dev -- --host 127.0.0.1
```

Open http://127.0.0.1:5173/.

The Vite development server proxies `/api` and `/health` requests to the backend at port 8000.

## Build the Frontend

```powershell
cd "C:\Application Development\UseCases\SupportHub\Frontend"
npm run build
npm run preview
```

The build runs TypeScript validation before generating the production files in `Frontend/dist`.

## API Areas

The API uses the `/api/v1` prefix configured in `.env`.

| Area | Purpose |
|---|---|
| `/auth` | Registration, login, and current-user lookup |
| `/users` | Profiles, roles, agents, activation, and audit actions |
| `/tickets` | Ticket creation, listing, details, assignment, and status changes |
| `/tickets/{id}/messages` | Public and internal ticket messages |
| `/tickets/{id}/attachments` | Ticket attachment upload and download |
| `/kb` | Public and managed knowledge base content |
| `/faqs` | Public and managed FAQ content |
| `/dashboard/summary` | Role-aware dashboard summary |

## User Roles

### Customer

- Register and sign in
- Create tickets
- View owned tickets
- Add public replies
- Upload and download permitted attachments

### Agent

- View the ticket queue
- Update ticket status and priority
- Be assigned to tickets
- Add public or internal messages

### Administrator

- Perform all agent actions
- Manage users and roles
- Manage knowledge base content
- Manage FAQ content
- View administrative dashboard and audit information

## Attachment Storage

Attachments use local storage by default. Configure `SUPABASE_URL`, `SUPABASE_SERVICE_ROLE_KEY`, and `SUPABASE_STORAGE_BUCKET` to use Supabase storage when the storage service is configured for it.

Keep storage credentials private and never expose `SUPABASE_SERVICE_ROLE_KEY` in frontend code or `VITE_*` variables.

## Deployment

### Backend

The backend includes `Backend/render.yml` for deployment on Render. Configure these environment variables in the deployment environment:

- `DATABASE_URL`
- `SECRET_KEY`
- `ENVIRONMENT=production`
- `CORS_ORIGINS`
- Optional Supabase variables
- Optional `ACCESS_TOKEN_EXPIRE_MINUTES`

### Frontend

Deploy `Frontend/dist` to a static host and set `VITE_API_URL` to the deployed backend API URL before building.

`Frontend/vercel.json` provides an SPA rewrite rule for Vercel.

For Vercel project settings, environment variables, and deployment checks, see [Frontend/VERCEL_DEPLOYMENT.md](./Frontend/VERCEL_DEPLOYMENT.md).

## Development Notes

- Public customer registration always creates a customer account.
- Administrator and agent roles must be assigned through backend/admin processes.
- JWTs are stored by the frontend in browser local storage.
- CORS origins must include every frontend origin that calls the API.
- Update migrations instead of modifying an existing applied migration.
