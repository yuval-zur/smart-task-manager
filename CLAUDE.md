# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

# אתר משימות חכם

פרויקט לימודי של סטודנט למדעי המחשב, מתחיל ב-Python.
המטרה: פרויקט תיק עבודות לחיפוש משרת סטודנט (QA, אוטומציה, פיתוח).

התוכנית המלאה, שלב אחרי שלב: @plan.md

## כללי עבודה
- לעבוד שלב אחד בכל פעם, לפי הסדר ב-plan.md. לא לקפוץ קדימה.
- להסביר כל דבר חדש במילים פשוטות, כי אני מתחיל.
- להציע את הקוד ולהסביר אותו, ולא לכתוב הכול לבד. אני רוצה להבין כל שורה.
- לפני כל שלב חדש: לעצור, לסכם מה נעשה, ולחכות לאישור שלי.
- לעשות commit אחרי כל דבר קטן שעובד.
- הודעות ה-commit תמיד באנגלית בלבד (לא בעברית).
- לעולם לא להעלות את הקובץ .env או מפתח API ל-Git.

## מחסנית
Python 3.12, FastAPI, SQLite, PyTest, Ruff, GitHub Actions, Claude API

## Project status

**Last updated: 2026-11-09.** Stages 0, 1 and 2 of `plan.md` are DONE (all checkboxes marked). Stage 3 (PyTest) has NOT started: per the working rules, summarize and wait for the user's approval before beginning it.

What exists now:
- Stage 0: Python 3.12, VS Code, Git + private GitHub repo `smart-task-manager`, `.venv`, `.gitignore`, `README.md`, first commit.
- Stage 1: FastAPI + uvicorn installed and pinned in `requirements.txt`; first in-memory version of `GET/POST /tasks`.
- Stage 2: tasks are stored in SQLite with hand-written SQL (`sqlite3`, no ORM), using `?` placeholders everywhere a user value is involved (the user was taught what SQL injection is).
  - `app/database.py`: `DB_PATH = "tasks.db"` (a module-level variable, so stage 3 tests can point to a separate temporary DB), `get_connection()` (with `row_factory = sqlite3.Row`) and `init_db()` (`CREATE TABLE IF NOT EXISTS tasks`: `id`, `title`, `due_date` as TEXT, `category` as TEXT with default 'בית', `done` as INTEGER 0/1). `init_db()` is called once when `app/main.py` is imported.
  - `app/models.py`: `Category = Literal["לימודים", "עבודה", "בית"]`; `TaskCreate` (`title` with `min_length=1`, optional `due_date`, `category` default "בית"); `Task` (adds `id` and `done=False`); `TaskUpdate` (all fields optional, for PATCH).
  - `app/main.py`: `GET /tasks` (optional `?done=true|false` filter), `POST /tasks`, `GET /tasks/{task_id}` (404 if missing), `PATCH /tasks/{task_id}` (partial update built from only the fields sent; 404 if missing), `DELETE /tasks/{task_id}` (204; 404 if missing).
  - Verified manually in `/docs`, and data survives a server restart.
- `tasks.db` is in `.gitignore` (the DB file is local data and never committed).
- All commit messages so far are in English. The README has a "Ideas for the future" section about user-defined categories (a possible extension after stage 7: a `categories` table and `/categories` endpoints; the AI parser would then receive the user's current categories). The fixed three categories stay for now.

Behaviors to cover with tests in stage 3:
- `PATCH` with an empty body `{}` returns 400. This check happens BEFORE the existence check, so `PATCH /tasks/999` with `{}` returns 400, while `PATCH /tasks/999` with `{"done": true}` returns 404.
- `PATCH` with `"title": null`, `"category": null` or `"done": null` returns 422; `"due_date": null` is allowed and clears the date.
- Empty title returns 422; an unknown category (e.g. "ספורט") returns 422; `GET /tasks?done=maybe` returns 422; `GET /tasks/abc` returns 422.
- `GET /tasks?done=true` with no completed tasks returns 200 and `[]` (correct behavior, not an error).
- `DELETE` twice on the same id: 204, then 404.

Not built yet: tests, CI, Ruff, AI parser (`POST /tasks/from-text`), evals.

Open item: confirm `__pycache__/` is listed in `.gitignore`.

Environment notes (the user is on Windows, PowerShell, project at `C:\biu\project`):
- Activate the venv with `.venv\Scripts\Activate.ps1` (a `(.venv)` prefix must show in the prompt). PowerShell's execution policy was already set with `Set-ExecutionPolicy -Scope CurrentUser -ExecutionPolicy RemoteSigned`.
- Always run commands from the project root (`C:\biu\project`), never from inside `app/`: the relative path `tasks.db` would otherwise create a second, empty DB file in the wrong folder.
- Run the server with `uvicorn app.main:app --reload`; interactive docs at `http://127.0.0.1:8000/docs`. Stop it with Ctrl+C inside the terminal.
- If the table schema changes during development, delete `tasks.db` (with the server stopped) and let `init_db()` recreate it; `CREATE TABLE IF NOT EXISTS` does not alter an existing table.
- VS Code must use the `.venv` interpreter (Ctrl+Shift+P, then "Python: Select Interpreter", or enter `C:\biu\project\.venv\Scripts\python.exe`) or Pylance shows false "could not be resolved" warnings on imports.
- After installing any new library, refresh `requirements.txt` with `pip freeze > requirements.txt`.
- Before every commit, save files (`Ctrl+S`) and run `git status`. Once, a commit of `models.py` happened while the file was empty. `git diff` opens a pager; exit with `q` (or use `git --no-pager diff`).

## How to work with this user

- See "כללי עבודה" above. In addition: prefer simple, working code over clever or feature-complete code, and each stage ends with a working version pushed to GitHub.
- Stage 2 deliberately uses **hand-written SQL with `sqlite3`**, not an ORM like SQLAlchemy, so the user learns SELECT/INSERT/UPDATE/DELETE directly.
- From stage 4 onward: one branch per feature, merged to main via Pull Request after CI passes.

## Planned stack

Python 3.12, FastAPI + uvicorn, Pydantic, SQLite, PyTest (+ `pytest-cov`, FastAPI `TestClient`), Ruff, GitHub Actions, Claude API (a fast/cheap model such as Haiku) with `python-dotenv`. Dependencies go in `requirements.txt`; a `.venv` virtual environment is used.

## Planned commands (`uvicorn app.main:app --reload` is verified as of stage 1; the rest are not yet verified)

```bash
python -m venv .venv                  # create the virtualenv
pip install -r requirements.txt
uvicorn app.main:app --reload         # run the server; interactive docs at /docs
pytest                                # run all tests (goal: 15+ API tests, 80%+ coverage)
pytest tests/test_tasks.py::test_name # run a single test
pytest --cov=app                      # coverage
ruff check .                          # lint
python evals/run_evals.py             # AI quality evals: calls the real model, costs money, run manually only
```

## Planned architecture

- `app/main.py`: FastAPI app and all endpoints: `GET/POST /tasks`, `GET/PATCH/DELETE /tasks/{id}` (404 for missing tasks), filtering such as `GET /tasks?done=false`, and `POST /tasks/from-text`.
- `app/models.py`: Pydantic task model: id, title (non-empty), optional due date, done flag, and category (one of three: לימודים / עבודה / בית, i.e. studies / work / home).
- `app/database.py`: SQLite connection and tasks table. Tests must run against a separate, empty database, never the user's real data.
- `app/ai_parser.py`: `parse_task(text)` sends free text (Hebrew or English) to the LLM and returns structured `{title, due_date, due_time, category}`. Key requirements:
  - The prompt must include today's date so relative dates ("on Thursday", "in two weeks") resolve correctly.
  - The model output is validated with Pydantic (title present, valid date, category in the allowed set).
  - On any failure (invalid output, non-JSON, timeout), fall back to saving the original text as the title with no date. Never crash.
- Two kinds of AI testing, kept separate:
  - **Mock tests** (`tests/test_ai_parser.py`): replace the LLM call via `monkeypatch`/`unittest.mock`. They run in CI and never hit the real API.
  - **Evals** (`evals/examples.json` + `evals/run_evals.py`): 20–30 labeled sentences scored against the real model (e.g. "date correct: 26/30"). Manual only, never in CI.
- `.github/workflows/tests.yml`: CI runs `pytest` and Ruff on every push.

## Secrets

The Anthropic API key lives in `.env`, loaded with `python-dotenv`. `.env` and `.venv` must be in `.gitignore`. If a key is ever committed, it must be revoked immediately.
