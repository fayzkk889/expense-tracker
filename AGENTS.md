# AGENTS.md — AI Guidance for Expense Tracker

> This file directs any AI coding agent (Antigravity, Claude Code, Cursor, Copilot, etc.)
> working on this project. Read this ENTIRELY before writing any code.

---

## 1. PROJECT OVERVIEW

**What we are building:** A Personal Expense Tracker — a small, well-structured full-stack web app.

**Why this project:** It has a clean domain (users, categories, expenses), natural validation rules, relational data, and enough surface area to demonstrate architecture quality without feature bloat.

**Philosophy:** Small and correct beats large and impressive. Every file must earn its place.

---

## 2. TECH STACK (NON-NEGOTIABLE)

| Layer       | Technology         | Why                                      |
|-------------|-------------------|------------------------------------------|
| Backend     | Python 3.11+ Flask | Required by assessment                  |
| Frontend    | React (Vite)      | Required by assessment                   |
| Database    | SQLite (via SQLAlchemy) | Relational, zero setup, portable    |
| Testing     | pytest (back), Vitest (front) | Lightweight, fast              |
| Validation  | Marshmallow (back), Zod (front) | Schema-based, explicit        |
| HTTP Client | Axios              | Clean error handling                    |

**Do NOT add:** Redux, TypeScript, Docker, authentication, ORMs other than SQLAlchemy, CSS frameworks beyond basic Tailwind or plain CSS. Keep it minimal.

---

## 3. ARCHITECTURE & FOLDER STRUCTURE

```
expense-tracker/
│
├── backend/
│   ├── app/
│   │   ├── __init__.py          # Flask app factory (create_app function)
│   │   ├── config.py            # Config classes (Dev, Test, Prod)
│   │   ├── extensions.py        # db = SQLAlchemy(), ma = Marshmallow()
│   │   ├── models/
│   │   │   ├── __init__.py
│   │   │   ├── category.py      # Category model
│   │   │   └── expense.py       # Expense model
│   │   ├── schemas/
│   │   │   ├── __init__.py
│   │   │   ├── category.py      # Category serialization + validation
│   │   │   └── expense.py       # Expense serialization + validation
│   │   ├── routes/
│   │   │   ├── __init__.py      # Blueprint registration
│   │   │   ├── categories.py    # /api/categories endpoints
│   │   │   └── expenses.py      # /api/expenses endpoints
│   │   ├── errors.py            # Centralized error handlers
│   │   └── seed.py              # Seed default categories
│   ├── tests/
│   │   ├── conftest.py          # Fixtures (test client, test db)
│   │   ├── test_categories.py
│   │   ├── test_expenses.py
│   │   └── test_validation.py   # Edge case validation tests
│   ├── requirements.txt
│   └── run.py                   # Entry point
│
├── frontend/
│   ├── src/
│   │   ├── api/
│   │   │   └── client.js        # Axios instance + API functions
│   │   ├── components/
│   │   │   ├── ExpenseForm.jsx   # Add/edit expense form
│   │   │   ├── ExpenseList.jsx   # Table of expenses (sortable)
│   │   │   ├── CategoryBadge.jsx # Category display chip
│   │   │   ├── Summary.jsx       # Monthly summary/totals
│   │   │   └── ErrorBanner.jsx   # Global error display
│   │   ├── hooks/
│   │   │   ├── useExpenses.js    # Expense CRUD + clearAll hook
│   │   │   └── useCategories.js  # Category fetching hook
│   │   ├── utils/
│   │   │   └── date.js           # getLocalDate() — timezone-safe date helper
│   │   ├── validation/
│   │   │   └── schemas.js        # Zod schemas mirroring backend
│   │   ├── App.jsx               # Main layout + all-time total stats
│   │   ├── App.css
│   │   └── main.jsx
│   ├── package.json
│   └── vite.config.js           # Proxy /api to Flask
│
├── AGENTS.md                    # THIS FILE — AI guidance
├── README.md                    # Technical decisions doc
├── start.bat                    # One-click startup script (Windows)
└── .gitignore
```

**Rules:**
- One model per file. One route blueprint per resource.
- No circular imports. Extensions live in extensions.py, imported everywhere.
- App factory pattern is mandatory (create_app function). This enables test isolation.
- Frontend components are single-responsibility. No god components.

---

## 4. DATABASE SCHEMA

```sql
-- categories table
CREATE TABLE categories (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    name        VARCHAR(50) NOT NULL UNIQUE,
    color       VARCHAR(7) NOT NULL DEFAULT '#6B7280',  -- hex color
    created_at  DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP
);

-- expenses table
CREATE TABLE expenses (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    amount      DECIMAL(10,2) NOT NULL,
    description VARCHAR(200) NOT NULL,
    category_id INTEGER NOT NULL,
    date        DATE NOT NULL,
    created_at  DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at  DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (category_id) REFERENCES categories(id) ON DELETE RESTRICT
);
```

**Constraints and rules:**
- amount must be > 0 and <= 999999.99 (enforce in schema AND model)
- description must be 1-200 chars, stripped of leading/trailing whitespace
- date cannot be in the future (enforce in schema validation)
- category_id must reference an existing category (FK constraint + schema validation)
- ON DELETE RESTRICT: cannot delete a category that has expenses linked to it
- No soft deletes. Hard delete only. Keep it simple.

---

## 5. API DESIGN

Base URL: `/api`

### Categories

| Method | Endpoint              | Body                          | Response         | Status |
|--------|-----------------------|-------------------------------|------------------|--------|
| GET    | /api/categories       | —                             | [Category]       | 200    |
| POST   | /api/categories       | { name, color? }              | Category         | 201    |
| DELETE | /api/categories/:id   | —                             | { message }      | 200    |

### Expenses

| Method | Endpoint              | Body                                      | Response                  | Status |
|--------|-----------------------|-------------------------------------------|---------------------------|--------|
| GET    | /api/expenses         | —                                         | [Expense]                 | 200    |
| GET    | /api/expenses/:id     | —                                         | Expense                   | 200    |
| POST   | /api/expenses         | { amount, description, category_id, date }| Expense                   | 201    |
| PUT    | /api/expenses/:id     | { amount, description, category_id, date }| Expense                   | 200    |
| DELETE | /api/expenses/:id     | —                                         | { message }               | 200    |
| DELETE | /api/expenses/all     | —                                         | { message, count }        | 200    |
| GET    | /api/expenses/summary | ?month=YYYY-MM                            | Summary                   | 200    |

### Query Parameters for GET /api/expenses

| Param       | Type     | Description                    |
|-------------|----------|--------------------------------|
| category_id | integer  | Filter by category             |
| start_date  | string   | Filter expenses from this date |
| end_date    | string   | Filter expenses until this date|
| sort        | string   | "date", "amount" (default: date)|
| order       | string   | "asc", "desc" (default: desc)  |

### Error Response Format (ALWAYS use this shape)

```json
{
  "error": {
    "code": "VALIDATION_ERROR",
    "message": "Human readable message",
    "details": {
      "amount": ["Must be greater than 0"],
      "date": ["Cannot be in the future"]
    }
  }
}
```

Error codes: VALIDATION_ERROR, NOT_FOUND, CONFLICT, INTERNAL_ERROR

**Rules:**
- Always return JSON. Never return HTML error pages.
- Always set Content-Type: application/json.
- Use proper HTTP status codes: 200, 201, 400, 404, 409, 500.
- 409 CONFLICT when trying to delete a category that has expenses.

---

## 6. VALIDATION RULES (CRITICAL — ENFORCE EVERYWHERE)

### Backend (Marshmallow schemas)

```
ExpenseSchema:
  amount:       Required, Float, Range(min=0.01, max=999999.99)
  description:  Required, String, Length(min=1, max=200), stripped
  category_id:  Required, Integer, must exist in DB
  date:         Required, Date (YYYY-MM-DD), cannot be future

CategorySchema:
  name:         Required, String, Length(min=1, max=50), unique, stripped
  color:        Optional, String, Regexp(^#[0-9A-Fa-f]{6}$), default #6B7280
```

### Frontend (Zod schemas — must mirror backend exactly)

The frontend validates before sending. The backend validates again independently. Never trust client-side validation alone.

### Edge Cases to Handle

| Case                                  | Expected Behavior                           |
|---------------------------------------|---------------------------------------------|
| amount = 0                            | 400: "Must be greater than 0"               |
| amount = -5                           | 400: "Must be greater than 0"               |
| amount = 1000000                      | 400: "Must be less than or equal to 999999.99" |
| amount = "abc"                        | 400: "Not a valid number"                   |
| description = "" (empty)              | 400: "Length must be between 1 and 200"     |
| description = "   " (whitespace only) | 400: "Description cannot be blank"          |
| description = 201 chars               | 400: "Length must be between 1 and 200"     |
| date = "2099-01-01" (future)          | 400: "Date cannot be in the future"         |
| date = "not-a-date"                   | 400: "Not a valid date"                     |
| category_id = 9999 (nonexistent)      | 400: "Category does not exist"              |
| category_id = "abc"                   | 400: "Not a valid integer"                  |
| DELETE category with expenses         | 409: "Cannot delete category with existing expenses" |
| DELETE expense id=9999                | 404: "Expense not found"                    |
| Duplicate category name               | 400: "Category name already exists" (caught by schema validation) |
| SQL injection in description          | Safe — SQLAlchemy parameterizes queries     |
| XSS in description ("<script>")       | React auto-escapes. Backend stores raw.     |
| Empty JSON body on POST               | 400: "Request body is required"             |
| Non-JSON content type                 | 400: "Content-Type must be application/json"|
| Very large request body (>1MB)        | 413: Rejected by Flask config               |

---

## 7. ERROR HANDLING STRATEGY

### Backend — Centralized in errors.py

```python
# All errors flow through registered error handlers
# NEVER use bare try/except. NEVER swallow exceptions.
# NEVER return HTML — always JSON.

@app.errorhandler(400)  -> { "error": { "code": "VALIDATION_ERROR", ... } }
@app.errorhandler(404)  -> { "error": { "code": "NOT_FOUND", ... } }
@app.errorhandler(409)  -> { "error": { "code": "CONFLICT", ... } }
@app.errorhandler(413)  -> { "error": { "code": "VALIDATION_ERROR", ... } }
@app.errorhandler(500)  -> { "error": { "code": "INTERNAL_ERROR", ... } }
@app.errorhandler(Exception) -> log traceback + return 500 JSON
```

### Frontend — Centralized in api/client.js

```
Axios interceptor catches all errors.
- Network error -> "Unable to connect to server"
- 400 -> Parse and display field-level errors
- 404 -> "Resource not found"
- 409 -> Display conflict message
- 500 -> "Something went wrong. Please try again."
- Never show raw error objects to user.
```

---

## 8. TESTING REQUIREMENTS

### Backend Tests (pytest) — MINIMUM required:

```
tests/
├── conftest.py              # app fixture with test DB, client fixture
├── test_categories.py       # 7 tests
│   ├── test_create_category_success
│   ├── test_create_category_duplicate_name
│   ├── test_create_category_missing_name
│   ├── test_delete_category_success
│   ├── test_delete_category_with_expenses_fails
│   ├── test_delete_category_not_found
│   └── test_list_categories
├── test_expenses.py         # 11 tests
│   ├── test_create_expense_success
│   ├── test_create_expense_invalid_amount
│   ├── test_create_expense_future_date
│   ├── test_create_expense_nonexistent_category
│   ├── test_update_expense_success
│   ├── test_delete_expense_success
│   ├── test_delete_expense_not_found
│   ├── test_get_expense_not_found
│   ├── test_list_expenses_with_filters
│   ├── test_expense_summary
│   └── test_delete_all_expenses_success
└── test_validation.py       # 6 tests
    ├── test_empty_body_returns_400
    ├── test_whitespace_description_rejected
    ├── test_negative_amount_rejected
    ├── test_invalid_date_format_rejected
    ├── test_zero_amount_rejected
    └── test_over_max_amount_rejected
```

**Test rules:**
- Each test uses a fresh database (fixture handles this).
- Tests are independent — no test depends on another's state.
- Test the API through the Flask test client, not model methods directly.
- Test both happy paths AND error paths.
- Name tests descriptively: test_<action>_<condition>_<expected_result>

### Frontend Tests (Vitest + React Testing Library)

Not implemented in current build. Frontend correctness is verified through production build (`npm run build`) and manual testing. If added, these would be the minimum:

- ExpenseForm renders and submits valid data
- ExpenseForm shows validation errors
- ExpenseList renders expense rows
- ErrorBanner appears on API failure

---

## 9. OBSERVABILITY

### Logging (Python logging module)

```python
import logging
logger = logging.getLogger(__name__)

# Log every request (use Flask's after_request)
# Log all errors with tracebacks
# Log database operations at DEBUG level
# NEVER log sensitive data
```

**Log format:** `[%(asctime)s] %(levelname)s in %(module)s: %(message)s`

**What to log:**
- Every incoming request (method, path, status code, duration)
- All validation failures (field, value type, not value)
- All database errors
- All unhandled exceptions with full traceback
- Category/expense creation and deletion events

**What NOT to log:**
- Successful reads (too noisy)
- Full request/response bodies (data privacy)

### Health Check Endpoint

```
GET /api/health -> { "status": "healthy", "database": "connected" }
```

If DB is unreachable, return: `{ "status": "unhealthy", "database": "disconnected" }` with status 503.

---

## 10. FRONTEND GUIDELINES

### Component Rules
- No inline styles except for dynamic, data-driven values (e.g. CategoryBadge uses inline styles for per-category colors). Use CSS classes for everything else.
- Every form input shows its validation error directly below it.
- Loading states: show spinner or "Loading..." for every async operation.
- Empty states: show helpful message when no expenses/categories exist.
- Optimistic UI is NOT allowed. Wait for server confirmation before updating state.
- Every button that triggers a destructive action (delete, clear all) needs a confirmation dialog.

### Date Handling
- Use `getLocalDate()` from `utils/date.js` whenever "today's date" is needed.
- Never use `new Date().toISOString().split('T')[0]` — it returns UTC, which is off by 1 day in UTC+ timezones.
- The date picker `max` attribute and default value both use `getLocalDate()`.

### Sorting & Display Features
- ExpenseList has sortable Date and Amount column headers (click to toggle asc/desc).
- An "All Time Total" stats bar above the main layout shows total amount + expense count.
- A "Clear All Expenses" button appears below the expense table when expenses exist.

### State Management
- Use React hooks only (useState, useEffect, useCallback, useMemo).
- Custom hooks for data fetching: useExpenses(), useCategories().
- No global state library. Props and hooks are sufficient for this scope.

### API Communication
- Single Axios instance with baseURL and interceptor.
- All API calls go through api/client.js — components never call Axios directly.
- Handle loading, error, and success states for every API call.

---

## 11. CODE STYLE RULES

### Python
- Use type hints on all function signatures.
- Max function length: 25 lines. If longer, extract a helper.
- No wildcard imports. No unused imports.
- Docstrings on all public functions (one-liner is fine).
- f-strings for string formatting. Never % or .format().
- All config values come from config.py, never hardcoded.

### JavaScript/React
- Functional components only. No class components.
- Destructure props in function signature.
- Use const by default. let only when reassignment is needed. Never var.
- Async/await over .then() chains.
- Name event handlers: handleSubmit, handleDelete, handleChange.

### Both
- No commented-out code in final version.
- No TODO comments in final version.
- No console.log/print statements in production code (use proper logging).

---

## 12. WHAT NOT TO BUILD

These are out of scope. Do NOT implement:
- User authentication / login / signup
- Multiple users or user-specific data
- File uploads / receipt images
- Charts or data visualization
- Dark mode
- Pagination (dataset will be small)
- Caching
- Rate limiting
- Deployment configs (Dockerfile, docker-compose, CI/CD)
- Environment variables for secrets (no secrets in this app)
- WebSockets or real-time updates

If tempted to add any of these, STOP. These add complexity without demonstrating what the evaluators care about.

---

## 13. COMMON AI AGENT FAILURE MODES (READ CAREFULLY)

| Failure Mode                        | Prevention                                              |
|-------------------------------------|---------------------------------------------------------|
| Generating huge files               | Max 150 lines per file. Split if larger.                |
| Adding unrequested features         | Check section 12 before every new file.                 |
| Inconsistent error formats          | Every error must match the format in section 5.         |
| Forgetting to validate on backend   | Frontend validation is a UX feature, NOT security.      |
| Using print() instead of logging    | Only logging module. Never print().                     |
| Circular imports                    | Extensions in extensions.py. Models import from there.  |
| Tests that depend on each other     | Fresh DB per test via fixture. No shared state.         |
| Hardcoding URLs or ports            | Use config. Frontend uses Vite proxy.                   |
| Over-engineering (adding patterns)  | No service layer. No repository pattern. Routes call models directly via SQLAlchemy. |
| Swallowing exceptions               | Log every exception. Re-raise or return proper error.   |
| Generating code without tests       | Write the test FIRST or IMMEDIATELY after the code.     |
| Missing edge case handling          | Check the edge case table in section 6 for every endpoint. |
| Returning HTML on errors            | Flask's default 404/500 are HTML. Override ALL in errors.py. |
| Not setting CORS headers            | Use flask-cors. Frontend runs on different port in dev. |
| Forgetting ON DELETE RESTRICT       | Enforce at DB level AND application level.              |

---

## 14. STEP-BY-STEP BUILD ORDER

Follow this exact order. Do not skip ahead.

### Phase 1: Backend Foundation (do first)
1. Set up Flask app factory with config (create_app, config.py, extensions.py)
2. Define models (Category, Expense) with all constraints
3. Define Marshmallow schemas with all validation rules
4. Set up centralized error handlers (errors.py)
5. Create seed.py with default categories (Food, Transport, Housing, Utilities, Entertainment, Other)
6. Write health check endpoint

### Phase 2: Backend API + Tests (do together)
7. Implement category routes (GET, POST, DELETE) + tests
8. Implement expense routes (GET, POST, PUT, DELETE) + tests
9. Implement expense summary endpoint + test
10. Implement expense filtering/sorting + tests
11. Write edge case validation tests (section 6 table)
12. Add request logging (after_request hook)

### Phase 3: Frontend (after backend is solid)
13. Set up Vite + React project with proxy config
14. Create Axios client with error interceptor
15. Build useCategories and useExpenses hooks
16. Build ExpenseForm with Zod validation
17. Build ExpenseList with delete confirmation
18. Build Summary component
19. Build ErrorBanner component
20. Add loading and empty states to all components
21. Write frontend component tests

### Phase 4: Polish & Documentation
22. Run all tests, fix any failures
23. Remove any console.log/print statements
24. Write README with technical decisions
25. Final review: check every edge case in section 6

---

## 15. README TEMPLATE

The README should cover these sections (concise, no fluff):

```markdown
# Expense Tracker

## What It Does
One paragraph. What the app does.

## Tech Stack & Decisions
- Why SQLite (portability, zero config, sufficient for single-user)
- Why Marshmallow (schema validation > manual checks)
- Why App Factory pattern (test isolation, config flexibility)
- Why no auth (out of scope, single-user app)

## How to Run
Step by step. Copy-paste-able commands.

## How to Test
How to run backend and frontend tests.

## Architecture
Brief explanation of the structure. Reference AGENTS.md for details.

## Tradeoffs & Weaknesses
- SQLite doesn't support concurrent writes (acceptable for single-user)
- No pagination (dataset assumed small)
- No auth (would add with Flask-Login + session-based auth)
- Frontend validation duplicates backend rules (intentional for UX)

## If I Had More Time
- Add charts (recharts)
- Add CSV export
- Add recurring expenses
- Add user authentication

## AI Usage
- Which AI tools were used
- How they were directed (reference AGENTS.md)
- What was reviewed/modified after generation
- Specific examples of AI output that was corrected
```

---

## 16. VERIFICATION CHECKLIST (RUN BEFORE SUBMISSION)

- [x] `pytest` passes with 0 failures (24 passed)
- [x] Frontend builds without errors (`npm run build`)
- [x] All edge cases from section 6 return correct errors
- [x] No console.log or print statements in code
- [x] No commented-out code
- [x] No hardcoded URLs or ports
- [x] Every API error returns JSON (not HTML)
- [x] Health check endpoint works
- [x] README has all sections from template
- [x] AGENTS.md is included in repo
- [x] Delete a category with expenses → 409 (not 500)
- [x] Future date expense → 400 (not accepted)
- [x] Empty description → 400 (not accepted)
- [x] Negative amount → 400 (not accepted)

---

## FINAL NOTE TO AI AGENT

You are building a submission that will be evaluated on STRUCTURE and CORRECTNESS, not features. When in doubt, do less but do it right. Every line of code should be:
1. Necessary
2. Tested
3. Validated
4. Observable (errors are visible)

Do NOT deviate from this document. If something is not specified here, ask before implementing.
