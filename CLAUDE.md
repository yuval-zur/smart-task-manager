# CLAUDE.md

Guidance for Claude Code (and any AI assistant) working in this repository.

## Project

Smart Task Manager: a FastAPI + SQLite task manager with a plain HTML/CSS/JavaScript interface.
`POST /tasks/from-text` uses an LLM (Claude Haiku) to turn a free-text sentence, in Hebrew or English, into a structured task with a date, a time and a category.

Stack: Python 3.12, FastAPI, Pydantic, SQLite (`sqlite3`, hand-written SQL), PyTest, Ruff, GitHub Actions, Anthropic API.

## Commands

On Windows use the `python -m` forms (some `.exe` launchers are blocked by Application Control). Run everything from the project root.

```
python -m pip install -r requirements.txt
python -m uvicorn app.main:app --reload   # dev server, docs at /docs
python -m pytest                          # all tests, no API key needed
python -m ruff check .                    # lint, also runs in CI
python -m evals.run_evals                 # AI quality evals: real API, costs money, manual only
python backup_db.py                       # back up the real database
```

## Architecture

- `app/main.py`: all endpoints (`/tasks`, `/tasks/{id}`, `/tasks/from-text`). The static files are mounted at `/` at the END of the file, so they do not swallow the API routes.
- `app/models.py`: Pydantic models (`TaskCreate`, `Task`, `TaskUpdate`, `TaskFromText`). Categories are `Literal["לימודים", "עבודה", "בית"]`.
- `app/database.py`: SQLite connection and schema. The path comes from `DB_PATH`, which defaults to the `TASKS_DB_PATH` environment variable or `tasks.db`.
- `app/ai_parser.py`: the LLM call (`ask_model`), JSON extraction and validation (`parse_task`).
- `app/static/`: two pages (`index.html`, `my-tasks.html`) with `add.js`, `tasks.js`, `common.js`, `style.css`, and a web app manifest.
- `run_app.py`, `start_app.bat`, `install_autostart.ps1`, `backup_db.py`: running the app in the background on Windows, with automatic backups.
- `tests/` and `evals/`: see Testing.

## Conventions

- **SQL:** always parameterized with `?`. Never build SQL with string formatting.
- **LLM output is untrusted input.** Validate it with Pydantic. On any failure (not JSON, invalid values, timeout) fall back to saving the original text as a plain task. The AI is an enhancement, never a dependency.
- **Frontend:** insert user text with `textContent`, never `innerHTML`. Handle dates as local `YYYY-MM-DD` strings; do not use `toISOString()` or `new Date("YYYY-MM-DD")` (both go through UTC). `common.js` must load before the page script, and scripts share one global scope.
- **Real data stays separate from development data.** The server listens on `127.0.0.1` only. Back up SQLite with `Connection.backup()`, never by copying a live file.

## Testing

- Every API test gets its own empty temporary database through the `client` fixture. Tests never touch the real `tasks.db`.
- Check the state after an action, not only the status code (for example, after a DELETE, request the task again).
- AI tests replace `ai_parser.ask_model` with `monkeypatch`. Patch `ask_model`, not `parse_task`: `main.py` imports `parse_task` by name, so patching it in `ai_parser` would not affect the endpoint.
- Tests and CI never call the real API and have no secrets.
- Evals (`evals/examples.json`) measure the model, with a score instead of pass/fail. Run them manually when the prompt changes, twice, to see the noise. Add real mistakes found in daily use to the examples.

## Git and secrets

- One branch per feature, merged through a Pull Request only when CI is green.
- Small commits. Commit messages are in English.
- The API key lives in `.env` (loaded with `python-dotenv`) and is never committed. If a key is ever committed, revoke it immediately.

## How the AI assistant should work here

The author is a computer science student learning Python, and this repository is both a project and a learning record.

- Work on one step at a time and propose the code with a short explanation of what it does. The author runs, reviews and understands every change.
- Explain new concepts in plain words.
- Stop and summarize before starting a new phase, and wait for approval.
- Code is not done until `python -m pytest` and `python -m ruff check .` pass.
- Prefer simple, working code over clever or feature-complete code.
