# Smart Task Manager

![Tests](https://github.com/yuval-zur/smart-task-manager/actions/workflows/tests.yml/badge.svg)

A task manager I use every day, built with Python and FastAPI. Type a sentence in Hebrew or English, like
"submit the calculus assignment Thursday morning", and an LLM turns it into a task with a date, a time and a category.

A full-stack web app: a REST API in Python (FastAPI and SQLite), a plain HTML/CSS/JavaScript interface, and an LLM-powered endpoint, covered by automated tests and CI.

| Add a task | My tasks |
| --- | --- |
| ![Add page](docs/screenshots/add.png) | ![Tasks page](docs/screenshots/tasks.png) |

## Features

- REST API: create, read, update and delete tasks, filter open or done tasks, clear errors (404, 422, 400)
- Free-text input: `POST /tasks/from-text` uses Claude Haiku to extract title, date, time and category
- Web interface with filters by day, status and category, tasks grouped by day
- Installable as an app from Chrome or Edge, runs in the background on Windows, starts at logon
- Automatic safe backups of the database

## Run it (three steps)

```
git clone https://github.com/yuval-zur/smart-task-manager.git
cd smart-task-manager
python -m venv .venv
.venv\Scripts\Activate.ps1        # macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
python -m uvicorn app.main:app --reload
```

Open http://127.0.0.1:8000 (API docs at `/docs`).

For the AI feature, add a `.env` file with `ANTHROPIC_API_KEY=your-key`. Without it, sentences are saved as plain tasks.

## Tests

```
python -m pytest
```

65 tests, run automatically by GitHub Actions on every push and Pull Request together with Ruff (linting).

- **API tests** use FastAPI's `TestClient` and a fresh temporary database for every test, so they never touch real data. They cover happy paths and failures: empty titles, missing tasks, invalid values, SQL-injection strings, a task deleted twice.
- **AI tests with mocks**: the model call is replaced with fixed answers, so the tests are fast, free, run in CI and need no API key. They check the fallback for six kinds of bad answers and for a timeout.
- **Evals**: see below.

## How the AI feature stays reliable

The model's answer is treated as untrusted input.

- The prompt contains today's date, so "on Thursday" and "in two weeks" resolve correctly, and tells the model to ignore instructions inside the sentence.
- The answer is validated with Pydantic (title present, real date and time, category from the allowed list).
- On any failure (not JSON, invalid values, timeout) the original sentence is saved as a plain task. The AI is an enhancement, never a dependency.
- Text longer than 500 characters or empty is rejected before the model is called.

## AI evaluation

Mock tests check my code. Evals measure the model. `evals/examples.json` holds 33 labeled sentences (Hebrew and English, including "the day after tomorrow", "in three weeks", and times written in words), and `python -m evals.run_evals` scores the real model on date, time and category (a few cents per run, manual only, never in CI). The script bypasses the fallback so model failures are counted, not hidden.

| Prompt version | Date | Time | Category | Everything right |
| --- | --- | --- | --- | --- |
| Baseline | 33/33 | 33/33 | 32/33 | 32/33 |
| With category definitions | 33/33 | 33/33 | 33/33 | 33/33 |

Each version was run twice with identical results. The examples were written by the author, so the score is an optimistic estimate; real mistakes found while using the app should be added to `evals/examples.json`.

## Project structure

```
app/            FastAPI app: main.py (endpoints), database.py (SQLite), models.py (Pydantic), ai_parser.py (LLM), static/ (HTML, CSS, JS)
tests/          API, AI (mocks), database, backup and page tests
evals/          labeled sentences and the scoring script
run_app.py      background launcher for everyday use
backup_db.py    safe database backup
```

## Technologies

Python 3.12, FastAPI, Pydantic, SQLite with hand-written SQL (no ORM, always with `?` placeholders), PyTest, Ruff, GitHub Actions, Claude API (Haiku), plain HTML/CSS/JavaScript, Windows Task Scheduler.

## Everyday use (Windows)

I run the app in the background on my own computer: `start_app.bat` starts it, and Windows Task Scheduler starts it at logon.

- The server listens on `127.0.0.1` only, so nobody else on the network can reach it.
- My real data is kept separate from development data, and a backup is made at every start with SQLite's `backup()`, which is safe while the server runs. A restore was tested.

## How it was built

Built step by step as a learning project, with Claude as an AI tutor and coding assistant. I ran, tested and reviewed every part. The working rules I gave the assistant are in [CLAUDE.md](CLAUDE.md).

## Ideas for the future

- **User accounts and cloud hosting:** login, a database that survives restarts, per-user limits on AI usage, and every query filtered by user.
- **User-defined categories:** let the user create, rename and delete categories instead of the three fixed ones (studies, work, home). This would add a `categories` table and new `/categories` endpoints, and the AI parser would receive the user's current category list with each request.
- **Browser test:** an automated end-to-end test of the interface (for example with Playwright). The filter logic in JavaScript is currently checked manually.
