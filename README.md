# BudgetBuddy — Milestone 1

Student Expense & Budget Management System (Infosys Springboard Milestone 1).

---

## 1. Project Overview

**BudgetBuddy** is a full-stack personal finance web application specifically engineered for students. It simplifies tracking daily allowances, pocket money, educational stipends, semester expenditures, category-based monthly budgets, and personal savings targets.

Milestone 1 establishes the rock-solid core relational backend, full JWT authentication pipeline, secure model integrity constraints, data isolation between user accounts, and a responsive React frontend dashboard.

---

## 2. Technology Stack

- **Backend**: Django 6.1 + Django REST Framework (DRF)
- **Authentication**: `djangorestframework-simplejwt` (Stateless JWT Access & Refresh tokens)
- **CORS Handling**: `django-cors-headers`
- **Database**: SQLite (`db.sqlite3`) for local development with check constraints & unique constraints
- **Frontend**: React 19 + Vite 8
- **Routing**: `react-router-dom` v7
- **HTTP Client**: Axios with interceptors for automatic JWT Bearer token injection and 401 handling

---

## 3. Database Design & Core Models

All financial records are tied directly to Django's built-in `User` authentication system via foreign keys with `CASCADE` deletion, ensuring complete cleanup without orphaned records.

1. **User** (`django.contrib.auth.models.User`):
   - Secure password hashing with PBKDF2. Never stores raw passwords.
2. **Profile** (`OneToOneField` with User):
   - `monthly_income`: Optional Decimal (`>= 0`).
   - `financial_preferences`: Optional JSON configuration.
   - `role`: Choices `student` (default) or `admin`.
3. **Income** (`ForeignKey` with User):
   - `amount`: Decimal (`>= 0`).
   - `income_type`: CharField (e.g. "Pocket Money", "Scholarship").
   - `date`: DateField.
   - `description`: Optional text.
   - `created_at`: DateTimeField.
4. **Expense** (`ForeignKey` with User):
   - `amount`: Decimal (`>= 0`).
   - `category`: CharField (e.g. "Food", "Travel", "Education", "Entertainment").
   - `date`: DateField.
   - `description`: Optional text.
   - `created_at`: DateTimeField.
5. **Budget** (`ForeignKey` with User):
   - `month`: DateField (YYYY-MM-01).
   - `category`: CharField.
   - `allocated_amount`: Decimal (`>= 0`).
   - `created_at`: DateTimeField.
   - **Constraint**: `unique_user_month_category_budget` prevents duplicate budgets for the same user, month, and category.
6. **SavingsGoal** (`ForeignKey` with User):
   - `goal_name`: CharField (e.g. "New Laptop Fund").
   - `target_amount`: Decimal (`>= 0`).
   - `amount_saved`: Decimal (`>= 0`, default 0.00).
   - `target_date`: Optional DateField.
   - `created_at`: DateTimeField.
7. **Notification** (`ForeignKey` with User):
   - `title`: CharField.
   - `message`: TextField.
   - `is_read`: BooleanField (default False).
   - `created_at`: DateTimeField.
8. **Report** (`ForeignKey` with User):
   - `report_type`: CharField (e.g. "Monthly Summary").
   - `period_start`: DateField.
   - `period_end`: DateField.
   - `generated_at`: DateTimeField.

---

## 4. Entity-Relationship (ER) Diagram

A high-resolution visual diagram is saved at `docs/ER_DIAGRAM.png`.

```mermaid
erDiagram
    USER ||--|| PROFILE : "1 : 1"
    USER ||--o{ INCOME : "1 : N"
    USER ||--o{ EXPENSE : "1 : N"
    USER ||--o{ BUDGET : "1 : N"
    USER ||--o{ SAVINGS_GOAL : "1 : N"
    USER ||--o{ NOTIFICATION : "1 : N"
    USER ||--o{ REPORT : "1 : N"

    USER {
        int id PK
        string username UK
        string email
        string password
        boolean is_active
        datetime date_joined
    }

    PROFILE {
        int id PK
        int user_id FK,UK
        string role "student/admin"
        decimal monthly_income ">= 0"
        json financial_preferences
    }

    INCOME {
        int id PK
        int user_id FK
        decimal amount ">= 0"
        string income_type
        date date
        string description
        datetime created_at
    }

    EXPENSE {
        int id PK
        int user_id FK
        decimal amount ">= 0"
        string category
        date date
        string description
        datetime created_at
    }

    BUDGET {
        int id PK
        int user_id FK
        date month
        string category
        decimal allocated_amount ">= 0"
        datetime created_at
    }

    SAVINGS_GOAL {
        int id PK
        int user_id FK
        string goal_name
        decimal target_amount ">= 0"
        decimal amount_saved ">= 0"
        date target_date
        datetime created_at
    }

    NOTIFICATION {
        int id PK
        int user_id FK
        string title
        string message
        boolean is_read
        datetime created_at
    }

    REPORT {
        int id PK
        int user_id FK
        string report_type
        date period_start
        date period_end
        datetime generated_at
    }
```

---

## 5. API Endpoints

### Authentication
- `POST /api/auth/register/` — Register new user (username, email, password, confirm password). Hashes password, auto-provisions student Profile.
- `POST /api/auth/login/` — Authenticate and receive `access` and `refresh` JWTs with user profile metadata.
- `POST /api/auth/token/refresh/` — Obtain a refreshed access token.
- `GET /api/auth/protected/` — Protected endpoint requiring `Bearer <token>`. Returns `{ message, username, role, email }` sourced from DB.

### Financial Records (All Filtered by `request.user`)
- `GET /api/incomes/` | `POST /api/incomes/`
- `GET /api/expenses/` | `POST /api/expenses/`
- `GET /api/budgets/` | `POST /api/budgets/`
- `GET /api/savings-goals/` | `POST /api/savings-goals/`
- `GET /api/notifications/`
- `GET /api/reports/`

---

## 6. Local Setup & Running the Project

### Prerequisites
- Python 3.10+
- Node.js 18+ and npm

### Backend Setup

```bash
cd backend
python -m pip install django djangorestframework djangorestframework-simplejwt django-cors-headers Pillow
python manage.py migrate
python manage.py seed_data
python manage.py runserver 127.0.0.1:8000
```

> **Seeded Test Credentials**:
> - Username: `student1`
> - Password: `Password123!`

### Frontend Setup

```bash
cd frontend
npm install
npm run dev
```
Open your browser at `http://127.0.0.1:5173/` (or port indicated by Vite).

---

## 7. Automated Testing

### Run Backend Unit & Integration Tests (16 Tests)
```bash
cd backend
python manage.py test
```

### Run Live System Integration Verification (End-to-End)
While the servers are running:
```bash
python test_live.py
```

---

## 8. Milestone 1 Completion Checklist

- [x] Django backend runs
- [x] React frontend runs
- [x] SQLite works
- [x] migrations work
- [x] User model works
- [x] Profile works
- [x] Income works
- [x] Expense works
- [x] Budget works
- [x] Savings Goal works
- [x] Notification works
- [x] Report works
- [x] relationships work
- [x] validation works
- [x] realistic test data exists
- [x] registration works
- [x] password hashing works
- [x] login works
- [x] JWT generated
- [x] JWT validation works
- [x] protected endpoint works
- [x] unauthenticated access rejected
- [x] invalid authentication rejected
- [x] role information available
- [x] User A cannot access User B's records
- [x] React registration works
- [x] React login works
- [x] React dashboard works
- [x] protected frontend route works
- [x] logout works
- [x] React communicates with Django
- [x] ER diagram exists (`docs/ER_DIAGRAM.png`)
- [x] README exists
