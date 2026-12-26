# Smart Task Manager

![Tests](https://github.com/yuval-zur/smart-task-manager/actions/workflows/tests.yml/badge.svg)

A task manager I use every day, built with Python and FastAPI. Type a sentence in Hebrew or English, like
"submit the calculus assignment Thursday morning", and an LLM turns it into a task with a date, a time and a category.

**Live demo: https://smart-task-manager-demo.onrender.com**

No sign-up. You get a private, temporary workspace with a few sample tasks. The demo runs on free hosting, so the first load can take up to a minute while the server wakes up.

Things to try in the box at the top of the page:

- `Submit the report next Thursday at 9am`
- `להגיש תרגיל בבדידה ביום חמישי בבוקר`
- `Prepare slides for the team meeting in two weeks`

| Add a task | My tasks |
| --- | --- |
| ![Add page](docs/screenshots/add.png) | ![Tasks page](docs/screenshots/tasks.png) |

## What this project shows

- **A full-stack app:** a REST API in Python (FastAPI and SQLite with hand-written SQL), a plain HTML/CSS/JavaScript interface, and an LLM-powered endpoint.
- **Testing:** more than 110 automated tests, including mocked LLM tests and a separate evaluation of the real model.
- **CI/CD:** every Pull Request runs tests, linting and a Docker build. A merge to `main` deploys automatically and is verified with a health check.
- **Handling untrusted input:** both user input and the model's answers are validated, and a public demo is protected with per-visitor data isolation, quotas and rate limits.

## Features

- REST API: create, read, update and delete tasks, filter open or done tasks, clear errors (404, 422, 400)
- Free-text input: `POST /tasks/from-text` uses Claude Haiku to extract title, date, time and category
- Web interface with filters by day, status and category, tasks grouped by day
- Installable as an app from Chrome or Edge, runs in the background on Windows, starts at logon
- Automatic safe backups of the database
- A public demo mode with private guest workspaces (see below)

## How the AI feature stays reliable

The model's answer is treated as untrusted input.

- The prompt contains today's date, so "on Thursday" and "in two weeks" resolve correctly, and tells the model to ignore instructions inside the sentence.
- The answer is validated with Pydantic (title present, real date and time within a sane range, category from the allowed list).
- On any failure (not JSON, invalid values, timeout) the original sentence is saved as a plain task. The AI is an enhancement, never a dependency.
- Text longer than 200 characters or empty is rejected before the model is called.
- The model's output length is capped, and token usage is logged for every call (the text itself is never logged).

## Tests

```
python -m pytest
```

More than 110 tests, run automatically by GitHub Actions on every push and Pull Request together with Ruff (linting).

- **API tests** use FastAPI's `TestClient` and a fresh temporary database for every test, so they never touch real data. They cover happy paths and failures: empty titles, missing tasks, invalid values, SQL-injection strings, a task deleted twice.
- **AI tests with mocks:** the model call is replaced with fixed answers, so the tests are fast, free, run in CI and need no API key. They check the fallback for bad answers and for a timeout.
- **Isolation tests:** one visitor can never read, change or delete another visitor's tasks (the API answers 404, so it does not even reveal that the task exists).
- **Limits tests:** the daily AI quotas, the per-IP rate limits, input validation and the task limit.
- **Migration test:** a database created by an older version of the app is upgraded without losing data.
- **Evals:** see below.

## AI evaluation

Mock tests check my code. Evals measure the model. `evals/examples.json` holds 33 labeled sentences (Hebrew and English, including "the day after tomorrow", "in three weeks", and times written in words), and `python -m evals.run_evals` scores the real model on date, time and category (a few cents per run, manual only, never in CI). The script bypasses the fallback so model failures are counted, not hidden.

| Prompt version | Date | Time | Category | Everything right |
| --- | --- | --- | --- | --- |
| Baseline | 33/33 | 33/33 | 32/33 | 32/33 |
| With category definitions | 33/33 | 33/33 | 33/33 | 33/33 |

Each version was run twice with identical results. The examples were written by the author, so the score is an optimistic estimate; real mistakes found while using the app should be added to `evals/examples.json`.

The evals also caught a real regression: after lowering the output limit to 200 tokens, 4 of 33 sentences came back with no usable answer. Measuring the actual token usage showed answers of up to about 270 tokens, so the limit is now 600.

## Demo mode

The public demo runs the same code with `DEMO_MODE=true`. In this mode:

- **Guest sessions:** the first visit creates a guest with a random id in an `HttpOnly`, `SameSite=Lax`, `Secure` cookie. The guest gets five sample tasks and a private workspace that expires after 24 hours.
- **Data isolation:** every task belongs to an owner, and every query is filtered by it. Outside demo mode everything belongs to a single local owner, so the everyday app behaves as before.
- **Validation:** titles up to 200 characters, due dates between 2000 and 2100, at most 50 tasks per guest.
- **Cost control for the AI:** 10 AI uses per guest per day and 200 per day for the whole demo, counted before the model is called. The API key belongs to a separate workspace with a monthly spend cap.
- **Rate limits per IP:** 60 API requests per minute, 5 AI sentences per minute and 10 new guests per hour. Blocked requests get a clear `429` message.
- **No cross-origin access:** the API serves only its own pages, and a test checks that a request from another origin gets no CORS approval.

The demo's database lives on the free host's temporary disk, so it is reset whenever the service restarts or is redeployed. This is acceptable for a demo and listed under future ideas.

## CI/CD and deployment

- **`test` job:** Ruff and PyTest.
- **`docker-build` job:** builds the Docker image, starts the container and checks that `/health` answers.
- **`deploy` job:** runs only after a push to `main` and only if both jobs above passed. It triggers a Render deploy for that exact commit, then polls `/health` until the live version matches the commit.
- `main` is protected: changes arrive through Pull Requests with the `test` and `docker-build` checks required.
- The service is described in `render.yaml` and runs from the `Dockerfile` as a non-root user with a health check. The API key is set only in the hosting dashboard and never in the repository.

## Run it locally

```
git clone https://github.com/yuval-zur/smart-task-manager.git
cd smart-task-manager
python -m venv .venv
.venv\Scripts\Activate.ps1        # macOS/Linux: source .venv/bin/activate
pip install -r requirements-dev.txt
python -m uvicorn app.main:app --reload
```

Open http://127.0.0.1:8000 (API docs at `/docs`). `requirements.txt` holds what the app needs at runtime, and `requirements-dev.txt` adds the test and lint tools.

For the AI feature, add a `.env` file with `ANTHROPIC_API_KEY=your-key`. Without it, sentences are saved as plain tasks.

Optional environment variables: `DEMO_MODE` (`true` for guest sessions and limits), `TASKS_DB_PATH` (database file), `AI_DAILY_PER_GUEST`, `AI_DAILY_GLOBAL` and `MAX_TASKS_PER_GUEST` (demo limits).

## Project structure

```
app/            FastAPI app
  main.py         endpoints, limits wiring
  database.py     SQLite and migrations
  models.py       Pydantic models and validation rules
  ai_parser.py    the LLM call and the fallback
  owner.py        who is the current owner (local user or guest)
  guests.py       guest sessions and sample tasks
  ai_quota.py     daily AI quotas
  rate_limit.py   per-IP rate limiting
  static/         HTML, CSS, JS
tests/          API, AI (mocks), isolation, limits, database, backup and page tests
evals/          labeled sentences and the scoring script
Dockerfile, render.yaml, .github/workflows/tests.yml    container, hosting and CI/CD
run_app.py      background launcher for everyday use
backup_db.py    safe database backup
```

## Technologies

Python 3.12, FastAPI, Pydantic, SQLite with hand-written SQL (no ORM, always with `?` placeholders), PyTest, Ruff, Docker, GitHub Actions, Render, Claude API (Haiku), plain HTML/CSS/JavaScript, Windows Task Scheduler.

## Everyday use (Windows)

I run the app in the background on my own computer: `start_app.bat` starts it, and Windows Task Scheduler starts it at logon.

- The server listens on `127.0.0.1` only, so nobody else on the network can reach it.
- My real data is kept separate from development data, and a backup is made at every start with SQLite's `backup()`, which is safe while the server runs. A restore was tested.

## How it was built

Built step by step as a learning project, with Claude as an AI tutor and coding assistant. I ran, tested and reviewed every part. The working rules I gave the assistant are in [CLAUDE.md](CLAUDE.md).

## Ideas for the future

- **Real user accounts and a persistent database:** login instead of anonymous guests, and a hosted database (for example PostgreSQL) that survives restarts.
- **User-defined categories:** let the user create, rename and delete categories instead of the three fixed ones (studies, work, home). This would add a `categories` table and new `/categories` endpoints, and the AI parser would receive the user's current category list with each request.
- **Browser test:** an automated end-to-end test of the interface (for example with Playwright). The filter logic in JavaScript is currently checked manually.
