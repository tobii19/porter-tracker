# 🚚 Porter Income & Expense Tracker API

A complete, production-ready **FastAPI** backend designed specifically for **Porter drivers and delivery partners** to track daily earnings, categorized expenses, multiple payment methods, EMI obligations, cash/online balances, real-time aggregated dashboards, and automated Excel/PDF exports.

---

## 🌟 Key Features

* **Authentication & Security**:
  * User registration with automated **6-digit Email OTP** verification (Resend API + Local console logger fallback).
  * Secure password hashing with **Bcrypt**.
  * **JWT (JSON Web Token)** Bearer authentication with strict per-user tenant isolation.
  * Password reset and OTP resend capabilities.
* **Income Tracking**:
  * Manual recording of end-of-day Porter earnings and tips.
  * Source tagging, notes, and date management.
* **Daily Expenses & Payment Methods**:
  * Specialized categories: `chai_nasto`, `petrol`, `other`, `gpay`, `bharatpay`.
  * Specialized payment channels: `cash`, `gpay`, `bharatpay`, `porter_cash`, `porter_online`.
* **EMI Management**:
  * Dedicated tracking for `gpay` EMI and `bharatpay` EMI payments.
* **Real-time Aggregated Dashboards**:
  * High-performance SQL aggregations (`SUM`, `CASE`, `GROUP BY`, `COALESCE`).
  * Overall Dashboard (`/dashboard`), Daily Dashboard (`/dashboard/daily?date=YYYY-MM-DD`), and Monthly Dashboard (`/dashboard/monthly?month=8&year=2026`).
  * Automatic computation of `Total Income`, `Total Expenses`, `Total EMI`, `Total Spent`, `Net Earnings`, `Cash Balance`, and `Online Balance`.
* **Analytics & Filtering**:
  * Date range filtering (`start_date`, `end_date`), category and payment method filtering.
  * Pagination (`page`, `page_size`) and sorting (`sort_by=date|amount`, `sort_order=asc|desc`).
  * Full-text description search across records.
* **File Exports**:
  * **Excel Export (`.xlsx`)**: Formatted multi-sheet workbook with KPI financial summary and full transaction history via `openpyxl`.
  * **PDF Export (`.pdf`)**: Formatted printable executive report via `reportlab`.

---

## 🏗️ Project Architecture

```text
porter-expense-api/
│
├── app/
│   ├── auth/                       # Security & JWT logic
│   │   ├── hashing.py              # Bcrypt password hasher
│   │   ├── jwt_handler.py          # JWT token creator & decoder
│   │   └── oauth.py                # OAuth2 token bearer dependency & tenant isolation
│   │
│   ├── core/
│   │   └── config.py               # Pydantic Settings & environment variables
│   │
│   ├── database/
│   │   └── database.py             # SQLAlchemy engine, session maker, get_db dependency
│   │
│   ├── models/                     # SQLAlchemy ORM models
│   │   ├── user.py                 # User table with OTP verification fields
│   │   ├── income.py               # Income table (Porter earnings)
│   │   ├── expense.py              # Expense table (Chai Nasto, Petrol, etc.)
│   │   ├── emi.py                  # EMI payments table (GPay, BharatPe)
│   │   ├── summary.py              # Optional daily summary table
│   │   └── __init__.py             # Model metadata exports
│   │
│   ├── schemas/                    # Pydantic V2 data validation schemas
│   │   ├── user.py                 # Auth request/response schemas
│   │   ├── income.py               # Income CRUD & pagination schemas
│   │   ├── expense.py              # Expense CRUD & pagination schemas
│   │   ├── emi.py                  # EMI CRUD & pagination schemas
│   │   ├── dashboard.py            # Dashboard KPI aggregate schemas
│   │   ├── reports.py              # Report breakdown schemas
│   │   └── __init__.py
│   │
│   ├── routers/                    # FastAPI route handlers
│   │   ├── auth.py                 # /auth (register, verify-otp, login, forgot-password)
│   │   ├── income.py               # /income (CRUD, filter, search, paginate)
│   │   ├── expense.py              # /expense (CRUD, filter, search, paginate)
│   │   ├── emi.py                  # /emi (CRUD, filter, search, paginate)
│   │   ├── dashboard.py            # /dashboard (/daily, /monthly)
│   │   ├── reports.py              # /reports (/categories, /export-excel, /export-pdf)
│   │   └── __init__.py
│   │
│   ├── services/                   # Business logic layer
│   │   ├── email.py                # OTP email sender with Resend + dev console fallback
│   │   ├── dashboard.py            # SQL-aggregated financial metric engine
│   │   └── reports.py              # Excel & PDF generation via BytesIO
│   │
│   └── main.py                     # FastAPI app factory, lifespan, CORS, middleware
│
├── alembic/                        # Alembic database migrations
│   ├── versions/
│   │   └── 001_initial_tables.py   # PostgreSQL schema migration
│   └── env.py
│
├── tests/                          # Automated Pytest test suite
│   ├── conftest.py                 # In-memory test DB & user fixtures
│   ├── test_auth.py                # Auth, OTP, JWT tests
│   ├── test_income.py              # Income CRUD & filtering tests
│   ├── test_expense.py             # Expense CRUD & filtering tests
│   ├── test_emi.py                 # EMI CRUD tests
│   ├── test_dashboard.py           # Dashboard math & aggregation formulas
│   └── test_reports.py             # Reports & Excel/PDF export tests
│
├── alembic.ini                     # Alembic configuration
├── pytest.ini                      # Pytest configuration
├── requirements.txt                # Production dependencies
├── .env.example                    # Sample environment variables
└── README.md
```

---

## ⚡ Quickstart Guide

### 1. Prerequisites
- Python 3.10+
- PostgreSQL (Local or Cloud such as [Neon](https://neon.tech), [Supabase](https://supabase.com), or [Render](https://render.com))

### 2. Clone & Setup Virtual Environment
```bash
# Navigate to project directory
cd "d:/Porter ETA"

# Create and activate virtual environment
python -m venv .venv
# On Windows:
.venv\Scripts\activate
# On Linux/macOS:
source .venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

### 3. Configure Environment Variables
Copy `.env.example` to `.env` and set your database connection details:
```env
# Application
APP_NAME="Porter Income & Expense Tracker API"
APP_ENV="development"
DEBUG=True

# PostgreSQL Database
# Format: postgresql://<user>:<password>@<host>:<port>/<dbname>
DATABASE_URL="postgresql://postgres:postgres@localhost:5432/porter_db"

# JWT Authentication
SECRET_KEY="your-super-secret-key-at-least-32-chars-long"
ALGORITHM="HS256"
ACCESS_TOKEN_EXPIRE_MINUTES=1440

# OTP & Email (Optional for development; if left empty, OTP prints directly to terminal)
RESEND_API_KEY=""
EMAIL_FROM="onboarding@resend.dev"
OTP_EXPIRE_MINUTES=10
```

### 4. Run Migrations & Start Server
```bash
# Run database migrations
alembic upgrade head

# Start FastAPI development server with auto-reload
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

Interactive API documentation will be available at:
* **Swagger UI**: [http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs)
* **ReDoc**: [http://127.0.0.1:8000/redoc](http://127.0.0.1:8000/redoc)

---

## 📊 Business Logic & Calculation Formulas

The tracker performs real-time SQL calculations based on the driver's daily entries:

$$\text{Total Income} = \sum \text{Porter Earnings}$$
$$\text{Total Expenses} = \sum \text{Daily Expenses (Chai Nasto, Petrol, Other, GPay, BharatPe)}$$
$$\text{Total EMI} = \sum \text{EMI Payments (GPay EMI, BharatPe EMI)}$$
$$\text{Total Spent} = \text{Total Expenses} + \text{Total EMI}$$
$$\mathbf{Net\ Earnings} = \text{Total Income} - \text{Total Spent}$$

### Example:
| Entry | Type | Amount |
| :--- | :--- | :--- |
| **Porter Earnings** | Income | ₹ 2,500 |
| **Chai Nasto** | Expense | ₹ 100 |
| **Petrol** | Expense | ₹ 500 |
| **GPay** | Expense | ₹ 250 |
| **BharatPe** | Expense | ₹ 150 |
| **GPay EMI** | EMI | ₹ 300 |
| **BharatPe EMI** | EMI | ₹ 200 |

* **Total Income**: ₹ 2,500
* **Total Expenses**: ₹ 1,000
* **Total EMI**: ₹ 500
* **Total Spent**: ₹ 1,500
* **Net Balance**: **₹ 1,000**

---

## 📡 API Reference Overview

### 🔐 Authentication (`/auth`)
| Method | Endpoint | Description |
| :--- | :--- | :--- |
| `POST` | `/auth/register` | Register user & receive 6-digit OTP |
| `POST` | `/auth/verify-otp` | Verify OTP & receive JWT access token |
| `POST` | `/auth/resend-otp` | Resend new OTP verification code |
| `POST` | `/auth/login` | Login with email/password & receive JWT token |
| `POST` | `/auth/forgot-password` | Send password reset OTP |
| `POST` | `/auth/reset-password` | Set new password with OTP |
| `GET` | `/auth/me` | Fetch authenticated user profile |

### 💰 Income API (`/income`)
| Method | Endpoint | Description |
| :--- | :--- | :--- |
| `POST` | `/income` | Record daily Porter income |
| `GET` | `/income` | List income records with date filters, sorting & pagination |
| `GET` | `/income/search` | Search income notes by keyword |
| `GET` | `/income/{id}` | Get income detail |
| `PUT` | `/income/{id}` | Update income entry |
| `DELETE` | `/income/{id}` | Delete income entry |

### 💸 Expense API (`/expense`)
| Method | Endpoint | Description |
| :--- | :--- | :--- |
| `POST` | `/expense` | Record expense (`chai_nasto`, `petrol`, `other`, etc.) |
| `GET` | `/expense` | List expenses with category & payment method filters |
| `GET` | `/expense/search` | Search expense descriptions |
| `GET` | `/expense/{id}` | Get expense detail |
| `PUT` | `/expense/{id}` | Update expense entry |
| `DELETE` | `/expense/{id}` | Delete expense entry |

### 💳 EMI API (`/emi`)
| Method | Endpoint | Description |
| :--- | :--- | :--- |
| `POST` | `/emi` | Record EMI payment (`gpay`, `bharatpay`) |
| `GET` | `/emi` | List EMI payments with pagination & sorting |
| `GET` | `/emi/search` | Search EMI descriptions |
| `GET` | `/emi/{id}` | Get EMI detail |
| `PUT` | `/emi/{id}` | Update EMI entry |
| `DELETE` | `/emi/{id}` | Delete EMI entry |

### 📈 Dashboard API (`/dashboard`)
| Method | Endpoint | Description |
| :--- | :--- | :--- |
| `GET` | `/dashboard` | Overall financial metrics & balances |
| `GET` | `/dashboard/daily?date=YYYY-MM-DD` | Daily breakdown for a specific date |
| `GET` | `/dashboard/monthly?month=8&year=2026` | Monthly aggregated financial overview |

### 📑 Reports & File Exports (`/reports`)
| Method | Endpoint | Description |
| :--- | :--- | :--- |
| `GET` | `/reports/categories` | Expense breakdown by category |
| `GET` | `/reports/income-expense` | High-level comparison summary |
| `GET` | `/reports/payment-method` | Expense breakdown by payment method |
| `GET` | `/reports/date-range` | Custom date range report |
| `GET` | `/reports/export-excel` | **Export complete history & summary to Excel (.xlsx)** |
| `GET` | `/reports/export-pdf` | **Export executive financial summary to PDF (.pdf)** |

---

## 🧪 Running Automated Tests

Run the complete test suite using Pytest:

```bash
pytest -v
```

Tests run in isolated in-memory SQLite instances and test:
1. Registration -> OTP Verification -> JWT Authentication.
2. User data isolation (a user cannot read/update/delete another user's records).
3. Income, Expense, and EMI CRUD operations.
4. Filtering by date, category, and payment method.
5. Exact financial formula verification on the dashboard.
6. Excel and PDF binary generation streams.

---

## 🚀 Deployment to Production

### Deploying to Render / Railway / Neon
1. Create a PostgreSQL database on [Neon](https://neon.tech) or Render.
2. In your deployment service dashboard, configure the environment variables:
   - `DATABASE_URL`: Your PostgreSQL connection string.
   - `SECRET_KEY`: A strong 64-character secret key.
   - `RESEND_API_KEY`: Your Resend API key for production emails.
3. Set start command:
   ```bash
   uvicorn app.main:app --host 0.0.0.0 --port $PORT
   ```
#   p o r t e r - t r a c k e r  
 