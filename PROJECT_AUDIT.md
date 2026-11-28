# SupportHub — Project Audit (`PROJECT_AUDIT.md`)

**Audit Date:** 2026-11-28  
**Repository Root:** `c:\Application Development\UseCases\SupportHub`

---

## 1. Existing Architecture and Folder Structure

```text
SupportHub/
├── .env                          # Local environment variables (gitignored)
├── .gitignore                    # Ignores .env and env
├── env/                          # Python 3.14.7 virtual environment
├── migrations/                   # Unused/empty Alembic directory at repo root
│   ├── env.py
│   ├── README
│   ├── script.py.mako
│   └── versions/                 # Empty
├── Backend/
│   ├── alembic.ini               # Points script_location = migrations (Backend/migrations)
│   ├── render.yml                # Render deployment spec (rootDir: backend - lowercase mismatch)
│   ├── requirements.txt          # FastAPI, SQLAlchemy, psycopg, alembic, pydantic-settings, etc.
│   ├── migrations/
│   │   ├── env.py                # Configured with settings.database_url & Base.metadata
│   │   └── versions/
│   │       └── ab700a95f43a_initial_database_schema.py  # Initial schema (applied)
│   └── app/
│       ├── main.py               # FastAPI app, CORS, /health, /health/db, router mounts
│       ├── core/
│       │   ├── config.py         # Settings via pydantic-settings + dotenv
│       │   ├── permissions.py    # JWT Bearer extraction, get_current_user, require_roles
│       │   └── security.py       # bcrypt hashing + HS256 JWT create/decode
│       ├── db/
│       │   ├── base.py           # Imports Base and all models for Alembic
│       │   └── database.py       # SQLAlchemy engine, SessionLocal, Base, get_db
│       ├── models/
│       │   ├── __init__.py
│       │   ├── enums.py          # UserRole, TicketStatus, TicketPriority, ArticleStatus
│       │   ├── user.py           # User
│       │   ├── ticket.py         # Ticket
│       │   ├── message.py        # TicketMessage
│       │   ├── attachment.py     # Attachment
│       │   ├── ticket_history.py # TicketStatusHistory
│       │   ├── article.py        # ArticleCategory, Article
│       │   └── faq.py            # FAQCategory, FAQ
│       ├── routers/
│       │   ├── __init__.py       # BUG: Contains a duplicate FastAPI() instance
│       │   ├── auth.py           # /api/v1/auth/register, /login, /me
│       │   ├── users.py          # /api/v1/users/me, /, /{id}/role, /{id}/deactivate
│       │   └── ticket.py         # /api/v1/tickets/ (singular filename; main.py imports `tickets`)
│       ├── schemas/
│       │   ├── auth.py           # TokenResponse
│       │   ├── user.py           # UserRegister, UserLogin, UserResponse, UserRoleUpdate
│       │   └── ticket.py         # TicketCreate, TicketUpdate, TicketResponse
│       ├── services/
│       │   ├── auth_service.py   # register_customer, authenticate_user, issue_token
│       │   └── ticket_service.py # create_ticket, get_ticket, list_tickets, update_ticket
│       └── scripts/
│           └── create_admin.py   # Interactive CLI script to seed an admin user
└── Frontend/
    └── vercel.json               # SPA rewrite rule; no frontend source files exist yet
```

---

## 2. Completed Features

- **Database Schema & Initial Migration:** All 9 planned tables (`users`, `tickets`, `ticket_messages`, `attachments`, `ticket_status_history`, `article_categories`, `articles`, `faq_categories`, `faqs`) and enums (`user_role`, `ticket_status`, `ticket_priority`, `article_status`) are defined in SQLAlchemy 2.0 models and captured in Alembic revision `ab700a95f43a`, which is already applied to the configured PostgreSQL database.
- **Core Auth & RBAC Foundation:** Password hashing (`passlib[bcrypt]`), JWT creation/decoding (`python-jose`), `get_current_user`, `require_agent`, `require_admin`, `/auth/register`, `/auth/login`, `/auth/me`, and `/users` endpoints exist.
- **Basic Ticket CRUD:** `POST /tickets/`, `GET /tickets/`, `GET /tickets/{id}`, `PATCH /tickets/{id}` with basic customer ownership check and `TicketStatusHistory` recording on status change.

---

## 3. Partially Completed Features

- **Tickets:** Missing filtering (status, priority, assignee, search), pagination, assignment history tracking, and staff/customer-friendly response details (e.g. customer/assignee names, message/attachment counts).
- **Users:** Missing user activation (`activate`), profile update, pagination/filtering, and audit logging of admin role/status changes.
- **Configuration & Deployment:** `Backend/render.yml` and `Frontend/vercel.json` exist, but `.env.example` files and `README.md` are missing.

---

## 4. Missing Features

### Backend
- **Conversations (`TicketMessage`):** No router, schemas, or service for creating/listing messages or internal notes.
- **Attachments (`Attachment`):** No router, schemas, service, file validation, or Supabase private Storage integration (nor local fallback/storage abstraction).
- **Knowledge Base (`Article`, `ArticleCategory`):** No router, schemas, or service for categories or articles (public published view + admin/agent CRUD + publish/archive).
- **FAQ (`FAQ`, `FAQCategory`):** No router, schemas, or service for FAQ categories or FAQs (public published view + admin CRUD).
- **Dashboards & Activity:** No role-specific dashboard statistics or recent activity endpoints.
- **Tests:** No `pytest` test suite or test configuration exists.

### Frontend
- **Entire Frontend Application:** `Frontend/` contains only `vercel.json`. No `package.json`, Vite, React, TypeScript, Tailwind CSS, router, API client, auth context, or pages/components exist yet.

---

## 5. Broken Features and Reproducible Errors

1. **Backend fails to start / import `app.main`:**
   - **Command:** `cd Backend; ..\env\Scripts\python.exe -c "import app.main"`
   - **Error:** `ImportError: cannot import name 'tickets' from 'app.routers' (C:\Application Development\UseCases\SupportHub\Backend\app\routers\__init__.py)`
   - **Cause:** `Backend/app/main.py` imports `tickets`, while the router file is named `Backend/app/routers/ticket.py`.
2. **Duplicate `FastAPI()` instance in `Backend/app/routers/__init__.py`:**
   - `routers/__init__.py` defines a second `FastAPI` app instead of exporting router modules.
3. **Unused root `migrations/` directory:**
   - A separate empty `migrations/` directory exists at the repo root alongside `Backend/migrations/`.
4. **Case sensitivity mismatch in `Backend/render.yml`:**
   - `rootDir: backend` (lowercase) vs actual directory `Backend/` (capitalized), which will fail on Linux/Render.
5. **`GET /api/v1/auth/me` lacks `response_model=UserResponse`:**
   - Returns the raw SQLAlchemy `User` ORM object, risking serialization issues or leaking `password_hash` if not filtered by a Pydantic response model.

---

## 6. Security Concerns

1. **`/auth/me` missing `response_model=UserResponse`:** Could expose `password_hash` in JSON serialization.
2. **No rate limiting** on `/auth/login` and `/auth/register`.
3. **No global exception handler** to guarantee internal errors never leak stack traces in production.
4. **No file upload validation or private storage** implemented yet for attachments.
5. **No audit trail** for admin actions (role changes, user deactivation/activation).
6. **`.gitignore`** only ignores `.env` and `env`; should also ignore `__pycache__/`, `*.pyc`, `node_modules/`, `dist/`, `.pytest_cache/`, `uploads/`, etc.
7. **Supabase Storage credentials:** `.env` currently has `DATABASE_URL`, `SECRET_KEY`, `MAX_UPLOAD_SIZE_MB`, `UPLOAD_DIR`, etc., but no `SUPABASE_URL` / `SUPABASE_SERVICE_ROLE_KEY` / `SUPABASE_STORAGE_BUCKET` yet.

---

## 7. Frontend / Backend Integration Issues

- Frontend has not been initialized yet (`Frontend/` only has `vercel.json`).
- Root `.env` defines `VITE_API_URL`, which Vite will only pick up if configured (`envDir` or `Frontend/.env`).

---

## 8. Database and Migration Issues

- `alembic current` in `Backend/` reports `ab700a95f43a (head)` — PostgreSQL connection and initial migration work.
- `TicketStatusHistory` only tracks `old_status` and `new_status` (no assignment history or event type if needed, or we can add an optional `TicketAssignmentHistory` or extend `TicketStatusHistory` safely via Alembic).
- `tickets` table lacks indexes on `status`, `priority`, `created_at` for efficient filtering and sorting.
- `articles` and `faqs` lack indexes on `status` / `is_published` / `category_id`.

---

## 9. Recommended Minimal Changes

1. **Phase 1:** Fix `Backend/app/routers/__init__.py` (remove duplicate `FastAPI()`), fix `tickets` vs `ticket` import in `Backend/app/main.py`, add `response_model=UserResponse` to `/auth/me`, add safe error handlers and rate limiting, and update `.gitignore`.
2. **Phase 2:** Add helpful indexes and assignment/audit support via a safe Alembic migration (without dropping any existing tables/data).
3. **Phase 3–7:** Complete backend services, schemas, and routers for Users, Tickets (filtering/search/pagination/assignment), Messages (with internal notes hidden from customers), Attachments (with validation + Supabase private Storage / local dev fallback when Supabase keys are absent), Knowledge Base, FAQ, and Dashboards.
4. **Phase 8:** Build the `Frontend/` React + TypeScript + Vite + Tailwind CSS application preserving the exact stack, connecting all public, auth, customer, agent, and admin views to `/api/v1`.
5. **Phase 9–11:** Write and run comprehensive `pytest` backend tests and frontend typecheck/build/tests, verify local startup of both servers, and prepare `.env.example`, `README.md`, `render.yml`, and `vercel.json`.

---

## 10. Existing Test Results and Known Pre-Existing Failures

- **Backend tests:** None exist yet (`pytest` not installed in `env/`).
- **Backend import check:** Failed (`ImportError: cannot import name 'tickets' from 'app.routers'`).
- **Alembic check:** `alembic current` succeeded (`ab700a95f43a (head)`).
- **Frontend tests/build:** No `package.json` or source files exist in `Frontend/` yet.
