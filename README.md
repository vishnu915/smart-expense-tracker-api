# Smart Expense Tracker API

A simple backend API for tracking personal expenses, built with **FastAPI**. It saves everything to a local JSON file — no database needed.

## What this project does

This is a small web API (not an app with buttons — you talk to it over the internet/localhost) that lets you:

- Add an expense
- See all your expenses
- Filter expenses by category (like "Food" or "Travel")
- Get the total amount spent (overall, or per category, or per month)
- Delete an expense

## How the code is organized

The code is split into three layers, so each part only does one job:

```
Your request
     │
     ▼
Routes        — handles the web request/response (the "front door")
     │
     ▼
Services      — the actual logic (adding up totals, filtering, etc.)
     │
     ▼
Storage       — reads and writes the JSON file
```

Why split it up like this? So each piece is easy to understand and test on its own. The routes don't need to know *how* data is saved, and the storage code doesn't need to know *why* data is being saved. If you ever wanted to swap the JSON file for a real database later, you'd only need to change the storage layer — nothing else.

## Folder Structure

```
expense-tracker-api/
├── README.md
├── AI_NOTES.md
├── requirements.txt
├── .gitignore
├── src/
│   ├── main.py         # Starts the app
│   ├── routes.py        # The API endpoints
│   ├── models.py        # What an "expense" looks like internally
│   ├── schemas.py        # Checks that incoming data is valid
│   ├── services.py       # The actual business logic
│   ├── storage.py        # Reads/writes the JSON file safely
│   ├── exceptions.py      # Custom error types
│   └── config.py         # Settings (file paths, logging)
├── tests/
│   ├── test_routes.py
│   ├── test_services.py
│   └── test_storage.py
└── data/
    └── expenses.json     # Where your data is saved (created automatically)
```

## Features

- Add an expense (checks that the title isn't empty, the amount is positive, and the date is valid)
- List all expenses
- Filter expenses by category
- See the total of all expenses
- See the total for one category
- See a monthly summary (total + breakdown by category) — this is the bonus feature
- Delete an expense
- Clear, consistent error messages when something goes wrong
- Logs important events (adding, deleting, errors) so you can see what happened
- Safe file saving, so the data file can't get corrupted or lost

## Installation

You need Python 3.12 or newer.

```bash
git clone <this-repo>
cd expense-tracker-api
python3 -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -r requirements.txt
```

## Running the Server

```bash
uvicorn src.main:app --reload
```

The API will now be running at `http://127.0.0.1:8000`.

## Running Tests

```bash
pytest
```

This runs 25 automated checks that confirm everything works as expected. The tests use their own temporary, throwaway data file, so they never touch your real `data/expenses.json` and are safe to run as many times as you like.

## Trying It Out (Swagger Docs)

Once the server is running, open this in your browser:

- `http://127.0.0.1:8000/docs`

This gives you a page where you can click on each endpoint, fill in some example data, and try it out — no need to write any code to test it.

## API Endpoints

| Method | Endpoint | What it does |
|---|---|---|
| POST | `/expenses` | Add a new expense |
| GET | `/expenses` | List all expenses (optionally filter with `?category=`) |
| GET | `/expenses/total` | Total of all expenses |
| GET | `/expenses/total/{category}` | Total for one category |
| GET | `/expenses/summary/monthly?month=YYYY-MM` | Total + category breakdown for a month |
| DELETE | `/expenses/{id}` | Delete one expense |

## Example Requests & Responses

### Add an expense

```bash
curl -X POST http://127.0.0.1:8000/expenses \
  -H "Content-Type: application/json" \
  -d '{"title": "Coffee", "amount": 4.50, "category": "Food", "date": "2026-07-01"}'
```

```json
{
  "id": "3f1b1c9a-2e3f-4b1e-9a2c-8d7e6f5a4b3c",
  "title": "Coffee",
  "amount": 4.5,
  "category": "Food",
  "date": "2026-07-01"
}
```

### List expenses in one category

```bash
curl "http://127.0.0.1:8000/expenses?category=Food"
```

### Total of everything

```bash
curl http://127.0.0.1:8000/expenses/total
```

```json
{ "total": 2500 }
```

### Total for one category

```bash
curl http://127.0.0.1:8000/expenses/total/Food
```

```json
{ "category": "Food", "total": 1200 }
```

### Monthly summary (bonus feature)

```bash
curl "http://127.0.0.1:8000/expenses/summary/monthly?month=2026-07"
```

```json
{
  "month": "2026-07",
  "total": 5400,
  "categories": {
    "Food": 1200,
    "Travel": 3000,
    "Shopping": 1200
  }
}
```

### Delete an expense

```bash
curl -X DELETE http://127.0.0.1:8000/expenses/3f1b1c9a-2e3f-4b1e-9a2c-8d7e6f5a4b3c
```

If it works, you get an empty "success" response. If the ID doesn't exist, you get a clear "not found" error instead.

## Why I Built It This Way

A few choices worth explaining:

- **Each expense gets a random unique ID.** This means IDs never clash, even without a database keeping count for you.
- **Saving data is done safely.** When saving, the code writes to a temporary file first, then swaps it in as the real file. This way, if the program crashed halfway through saving, you'd never end up with a broken, half-written file — you'd always have either the old complete version or the new complete version.
- **Only one request can save at a time.** If two requests tried to add an expense at the exact same instant, they could accidentally overwrite each other's changes. To prevent that, the code makes one request wait for the other to finish saving before it starts.
- **Category search ignores upper/lowercase.** So searching "food" and "Food" both give you the same results — small thing, but avoids a confusing bug.
- **The core logic can be tested without running the full web server.** Errors like "expense not found" are handled as plain Python errors first, and only turned into web error responses at the very last step. This makes the logic easier to test on its own.
- **The app only builds its internal "service" once and reuses it**, instead of rebuilding it on every single request — a small efficiency win with no downside.

## What I'd Add Next (Not Done — Out of Scope)

If this grew into a bigger real project, reasonable next steps would be:

- Paging through results if the list of expenses gets very long
- Sorting expenses by date or amount
- Editing an existing expense instead of just deleting it
- Swapping the JSON file for a real database
- More detailed logging for a live production system

These weren't built because the assignment specifically asked to keep things simple and not add extra features.