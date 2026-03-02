# Expense Tracker

Simple expense tracking app. Add expenses, assign categories, see monthly totals. Nothing fancy, just clean and correct.

Built with Flask + React + SQLite.

## Getting started

You need Python 3.11+ and Node.js installed.

Quickest way — run the startup script from the project root:

Windows:
start.bat

Or do it manually in two terminals:

Terminal 1 (backend):
cd backend
python -m pip install -r requirements.txt
python run.py

Terminal 2 (frontend):
cd frontend
npm install
npm run dev

Open http://localhost:5173 and you're good.

## Running tests

cd backend
python -m pytest -v

23 tests covering CRUD operations, validation edge cases (negative amounts, future dates, blank descriptions, nonexistent categories), and conflict handling (deleting a category that has expenses).

## How it's structured

Backend follows the Flask app factory pattern. create_app() in app/__init__.py. This was mainly so tests can spin up isolated app instances with their own in-memory databases instead of touching the real one.

Each resource (categories, expenses) gets its own model, schema, and route blueprint. Schemas handle validation through Marshmallow, so the routes stay thin, they just wire up requests to database operations.

Frontend is straightforward React with Vite. Custom hooks (useExpenses, useCategories) handle data fetching. Zod validates on the client side before anything hits the API, but the backend validates independently too, never trust the client.

All API errors come back as JSON in the same shape: { error: { code, message, details } }. No surprise HTML error pages.

## Decisions and tradeoffs

SQLite: zero setup, no server to run, good enough for a single-user app. The tradeoff is no concurrent writes, but that's fine here.

Marshmallow for validation: I could have done manual if/else checks in every route, but schema-based validation keeps things declarative and gives you consistent error formatting for free.

No auth: single-user app, didn't need it. If this grew to multi-user, I'd add Flask-Login with session-based auth.

Validation on both ends: yes the frontend and backend both validate the same rules. That's intentional. Frontend validation is for UX (instant feedback). Backend validation is for security (never trust what the client sends).

No pagination: dataset is small enough that it doesn't matter. Would add it if this was handling thousands of records.

## What I'd add with more time

Spending charts with Recharts, CSV export, recurring expenses, and proper user auth. Probably pagination too once the dataset grows.

## AI usage

I used Antigravity (AI coding agent) to build this. Directed it using an AGENTS.md file that laid out the architecture, validation rules, API contracts, edge cases, and build order before any code was written. The agent followed that spec.

I reviewed everything it generated, caught a Zod validation bug where it used .errors instead of .issues on the error object, and added a date picker max constraint it missed. All 23 tests were verified passing after each change.
