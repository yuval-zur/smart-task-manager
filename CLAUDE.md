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

**Last updated: 2026-11-05.** Stages 0 and 1 of `plan.md` are DONE (all checkboxes marked). Stage 2 (SQLite) has NOT started: per the working rules, summarize and wait for the user's approval before beginning it.

What exists now:
- Stage 0: Python 3.12, VS Code, Git + private GitHub repo `smart-task-manager`, `.venv`, `.gitignore`, `README.md`, first commit.
- Stage 1: FastAPI + uvicorn installed and pinned in `requirements.txt`.
  - `app/models.py`: Pydantic models `TaskCreate` (`title` with `min_length=1`, optional `due_date`) and `Task` (extends `TaskCreate` with `id` and `done=False`). No `category` field yet; it is added in stage 2.
  - `app/main.py`: FastAPI app with `GET /tasks` and `POST /tasks`. Tasks live in an in-memory list (`tasks`) with a `next_id` counter, so they are lost when the server stops (intentional for stage 1).
  - Verified manually in `/docs`: adding tasks, listing them, and a 422 error for an empty title.
- All commit messages so far are in English.

Not built yet: SQLite (`app/database.py`), `GET/PATCH/DELETE /tasks/{id}`, filtering, tests, CI, Ruff, AI parser, evals.

Open item: confirm `__pycache__/` is listed in `.gitignore` (recommended after stage 1).

Environment notes (the user is on Windows, PowerShell, project at `C:\biu\project`):
- Activate the venv with `.venv\Scripts\Activate.ps1` (a `(.venv)` prefix must show in the prompt). PowerShell's execution policy was already set with `Set-ExecutionPolicy -Scope CurrentUser -ExecutionPolicy RemoteSigned`.
- Run the server with `uvicorn app.main:app --reload`; interactive docs at `http://127.0.0.1:8000/docs`.
- After installing any new library, refresh `requirements.txt` with `pip freeze > requirements.txt`.
- Before every commit, save files (`Ctrl+S`) and run `git status`. Once, a commit of `models.py` happened while the file was empty.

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
