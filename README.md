# EVENT EASE — One Platform for Every Event Need

EVENT EASE is a full-stack event services and equipment rental marketplace built with **React + TypeScript + Vite + Tailwind CSS** on the frontend and **Python + Flask + SQLAlchemy + JWT** on the backend.

## Project Structure

```
EVENT EASE/
├── backend/
│   ├── app/
│   │   ├── models/          # SQLAlchemy models (users, catalog, events, bookings, finance, engagement)
│   │   ├── routes/          # REST API blueprints (auth, public, customer, vendor, communication, admin, docs)
│   │   ├── services/        # OTP, email, booking transactions, payments, notifications
│   │   └── utils/           # Password hashing, JWT RBAC decorators, rate limiter, file uploads
│   ├── tests/               # Pytest automated test suite
│   ├── run.py               # Flask entry point & CLI commands
│   ├── seed.py              # Demo categories, vendors, services, and rental products
│   └── requirements.txt
└── frontend/
    ├── src/
    │   ├── components/      # Navbar, Footer, DashboardShell, StatusBadge, SharedPanels
    │   ├── contexts/        # AuthContext, LanguageContext
    │   ├── locales/         # en.json, te.json, ta.json, hi.json
    │   ├── pages/           # Public pages, Auth pages, Customer/Vendor/Admin dashboards
    │   ├── routes/          # Role-based ProtectedRoute
    │   ├── services/        # Axios client with JWT refresh interceptor
    │   └── types/           # TypeScript interfaces
    └── package.json
```

## Setup & Running Locally

### 1. Backend (Python / Flask)

```powershell
cd backend
copy .env.example .env
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe seed.py
```

#### Create Initial Admin Account Securely
Admin credentials are never hardcoded. Create your admin account using the CLI:
```powershell
cd backend
.\.venv\Scripts\flask.exe --app run.py create-admin
```

#### Start the Backend Server
```powershell
cd backend
.\.venv\Scripts\python.exe run.py
```
The API will be available at `http://localhost:5000/api` (and API documentation at `http://localhost:5000/api/docs`).

#### Run Backend Automated Tests
```powershell
cd backend
.\.venv\Scripts\python.exe -m pytest -v
```

### 2. Frontend (React + TypeScript + Vite)

> **Prerequisite:** Install Node.js LTS (v18+ or v20+) if `node` and `npm` are not already installed on your machine.

```powershell
cd frontend
copy .env.example .env
npm install
npm run dev
```
Open `http://localhost:5173` in your browser.

## Important Configuration & Scope Notes

- **Email OTP:** Configure `MAIL_SERVER`, `MAIL_USERNAME`, and `MAIL_PASSWORD` in `backend/.env`. When SMTP is unconfigured and `DEV_OTP_MODE=true`, the API explicitly returns a clearly labelled development-only OTP and never pretends an email was sent.
- **Payments (Razorpay):** Configure `RAZORPAY_KEY_ID` and `RAZORPAY_KEY_SECRET` in `backend/.env`. Bookings are never marked as paid without backend signature verification.
- **Messaging:** Implemented as database-backed request/response conversations (not WebSocket real-time push).
- **Multi-Language Support:** `en.json`, `te.json`, `ta.json`, and `hi.json` translate the core navigation and hero experience; dashboard sub-views remain primarily in English with fallback support.
- **Database:** Uses SQLite (`backend/instance/event_ease.db`) locally and is compatible with PostgreSQL via `DATABASE_URL`.
