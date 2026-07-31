# AI Notes

Notes on how I used AI while building this project, and what I checked myself.

## 1. Which parts were AI-assisted

- **The overall project layout** — splitting the code into routes, services, and storage — was set up with AI help, based on the assignment instructions.
- **Repetitive code** — like the data validation rules (Pydantic schemas), the route definitions, and the test setup — was mostly written by AI first, since this kind of code is standard and doesn't need much creativity.
- **The README** — the section headings and example commands were AI-drafted first, then I checked them against the real running app to make sure they were accurate.

## 2. What I checked myself

- **I ran every endpoint by hand** using the running server, to make sure it actually behaved correctly — creating an expense gives back the right response, deleting one that doesn't exist gives an error, sending bad data gets rejected, and so on.
- **I checked the file-saving logic carefully.** Since all data lives in one JSON file, the worst bug would be that file getting corrupted. I made sure that if saving fails partway through, the old data stays safe instead of getting wiped or half-written.
- **I ran the tests multiple times, in different orders,** to make sure they don't depend on each other or leave leftover data behind.
- **I found and fixed a real bug the AI introduced:** the code originally had a field called `date` and also imported a type called `date` with the same name, which confused Python and crashed the app on startup. This wasn't obvious just from reading the code — I only caught it by actually running the app. It was a good reminder that AI-written code can look correct while still being broken. I fixed it by renaming how the date type was imported.

## 3. Improvements I made beyond what the AI gave me

- **Added protection against two requests happening at the same time.** The AI's first version safely saved to the file one request at a time, but didn't stop two requests from both trying to read/write at once. I added a simple lock so only one request can touch the file at a time.
- **Made category filtering ignore uppercase/lowercase differences**, so searching "food" and "Food" both work the same way — the original version would have missed matches due to case differences.
- **Added a check on the monthly summary endpoint** so that if someone enters a badly formatted month (like "July2026" instead of "2026-07"), the API gives a clear error instead of just silently returning an empty result.
- **Kept error-handling code separate from the business logic**, so the core logic can be tested on its own without needing to run the full web server.

## 4. AI suggestions I chose not to use

- **Using a real database (SQLite) "to make it easier to add features later."** I said no — the assignment specifically said not to use a database, and adding one anyway would go against the point of the task.
- **Adding an "edit expense" endpoint "for completeness."** I said no — it wasn't part of the requirements, and the assignment said not to add extra features beyond what's asked.
- **Adding login/authentication.** I said no — the assignment explicitly said not to include this.