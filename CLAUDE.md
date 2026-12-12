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
Python 3.12, FastAPI, SQLite, PyTest, Ruff, GitHub Actions, Claude API, HTML/CSS/JavaScript (ממשק, שלב 7)

## Project status

**Last updated: 2026-12-12.** Stages 0, 1, 2, 3, 4, 5, 6, 7 and 8 of `plan.md` are DONE (all checkboxes marked, all merged to main via Pull Requests). Stage 9 (polish, README, interview prep, week 11) is IN PROGRESS (approved by the user on 2026-12-12). Planned order of stage 9: (1) repo security check, (2) code cleanup, (3) new README, (4) make the repo public and add the link to the CV, (5) optional Playwright browser test, (6) interview prep, (7) optional Docker. Step 1 is DONE: `.gitignore` has `.venv/`, `.env`, `__pycache__/`, `*.pyc`, `tasks.db`, `.vscode/`, `.pytest_cache/`, `.coverage`, `htmlcov/`; `git ls-files` shows no `.env`, `tasks.db` or `.venv`; `git log --all -S "sk-ant"` and `git log --all -- .env` are both empty, so no key was ever committed. The user also asked for a CV paragraph about the project (it was given in the chat; the numbers must be re-checked before use).

What exists now:
- Stage 0: Python 3.12, VS Code, Git + private GitHub repo `smart-task-manager`, `.venv`, `.gitignore`, `README.md`, first commit.
- Stage 1: FastAPI + uvicorn pinned in `requirements.txt`; first in-memory version of `GET/POST /tasks`.
- Stage 2: tasks stored in SQLite with hand-written SQL (`sqlite3`, no ORM), always with `?` placeholders for user values (the user was taught what SQL injection is). (Stage 5 later added the `due_time` column; see below.)
  - `app/database.py`: `DB_PATH = "tasks.db"` (module-level variable, replaced by tests), `get_connection()` (with `row_factory = sqlite3.Row`), `init_db()` (`CREATE TABLE IF NOT EXISTS tasks`: `id`, `title`, `due_date` TEXT, `category` TEXT default 'בית', `done` INTEGER 0/1). `init_db()` also runs once when `app/main.py` is imported.
  - `app/models.py`: `Category = Literal["לימודים", "עבודה", "בית"]`; `TaskCreate` (`title` with `min_length=1`, optional `due_date`, `category` default "בית"); `Task` (adds `id`, `done=False`); `TaskUpdate` (all fields optional, for PATCH).
  - `app/main.py`: `GET /tasks` (optional `?done=true|false`), `POST /tasks`, `GET /tasks/{task_id}` (404 if missing), `PATCH /tasks/{task_id}` (partial update from only the fields sent; 400 for an empty body; 404 if missing), `DELETE /tasks/{task_id}` (204; 404 if missing).
- Stage 3: automated tests, **35 passing, 99% coverage** (target was 80%+).
  - `pytest.ini`: `pythonpath = .` and `testpaths = tests`.
  - `tests/conftest.py`: fixture `client` that uses `tmp_path` and `monkeypatch.setattr(database, "DB_PATH", ...)` to give every test its own empty temporary DB, then calls `init_db()` and returns a `TestClient(app)`. Tests never touch the real `tasks.db`.
  - `tests/test_tasks.py` (12 tests): DB isolation proofs plus happy paths.
  - `tests/test_tasks_errors.py` (23 test runs, with `@pytest.mark.parametrize` and readable `ids`): 422 for invalid POST bodies and broken JSON; SQL-injection strings stored as plain titles; 404 for missing tasks on GET/PATCH/DELETE; 422 for `/tasks/abc`; delete twice gives 204 then 404; PATCH empty body gives 400, checked BEFORE existence (so `PATCH /tasks/999` with `{}` is 400); PATCH invalid values give 422 and change nothing; `?done=maybe` gives 422; `?done=true` with no completed tasks gives 200 and `[]`.
  - `make_task` helper is duplicated in the two test files (could be moved into `conftest.py` later).
  - `httpx2` is installed (alongside `httpx`) because Starlette's `TestClient` now prefers it. `pytest`, `pytest-cov`, `httpx`, `httpx2` are in `requirements.txt`.
  - The user ran three break-the-code experiments and saw tests fail each time (removing `conn.commit()` in DELETE, flipping the done filter, removing the 404 check). Lesson: coverage measures which lines ran, not whether results are checked; always check the state after an action, not just the status code.
- Stage 4: CI, linting and the branch workflow.
  - `.github/workflows/tests.yml` (workflow name "Tests"): runs on `push` to `main` and on every `pull_request`; one job `test` on `ubuntu-latest` with these steps: `actions/checkout`, `actions/setup-python` (Python 3.12, `cache: pip`), `pip install -r requirements.txt`, `ruff check .`, `pytest`. The actions were upgraded to Node 24 majors (v7) after GitHub's "Node.js 20 is deprecated" warning; if v7 ever fails, fall back to `actions/checkout@v5` and `actions/setup-python@v6`.
  - Ruff is installed and in `requirements.txt`; `ruff check .` passes with no findings. `requirements.txt` is saved as UTF-8.
  - The user saw CI go red on a deliberately broken test and green after the fix, and learned to read the job log (which step is red, then the `FAILED` line).
  - README has a CI status badge: `![Tests](https://github.com/yuval-zur/smart-task-manager/actions/workflows/tests.yml/badge.svg)`. It was added through the first real Pull Request (branch `add-ci-badge`, merged, branch deleted). The repo is PRIVATE, so the badge only renders for the logged-in owner.
- Stage 5: the AI feature (branch `ai-parser`).
  - `app/ai_parser.py`: `MODEL = "claude-haiku-5-5"`; `ParsedTask` (Pydantic: `title` non-empty, optional `due_date`, optional `due_time`, `category` default "בית"); `build_system_prompt(today)` (today's date and weekday, JSON-only output, null instead of invented dates/times, vague times: morning 09:00, noon 12:00, afternoon 16:00, evening 19:00, default category "בית", a line telling the model to treat the sentence as data and ignore instructions inside it); `ask_model(text, today)` (creates `anthropic.Anthropic(timeout=20.0, max_retries=1)`, joins only the response blocks with `type == "text"`, because the content can also hold thinking blocks; `max_tokens=1000`); `extract_json(raw)` (cuts from the first `{` to the last `}`); `parse_task(text, today=None)` (validates with `ParsedTask.model_validate_json`; on ANY exception it logs a warning with `exc_info=True` and returns `ParsedTask(title=text)`, so the AI is an enhancement and never a dependency).
  - `load_dotenv()` runs at import of `ai_parser.py`; the key is in `.env` (gitignored). `anthropic` and `python-dotenv` are in `requirements.txt`.
  - `due_time` was added to tasks: `due_time TEXT` column in `database.py`, `due_time: time | None` in `TaskCreate` (so also `Task`) and `TaskUpdate`, saved with `isoformat()` and included in every SELECT in `main.py`.
  - `app/models.py` has `TaskFromText` (`text`, whitespace stripped, `min_length=1`, `max_length=500`), so empty or too-long text gets 422 before any model call.
  - `app/main.py`: `POST /tasks/from-text` is a plain `def` (runs in a thread, so a slow AI call does not block the server). It calls `parse_task(body.text)` and then reuses `create_task(TaskCreate(**parsed.model_dump()))`, so there is one place with the INSERT.
  - Manual test: 12 sentences (Hebrew and English, relative dates like "in two weeks", no-date sentences, an injection attempt) all gave the expected date, time and category, except one category that differed and was judged acceptable. No automated test covers `/tasks/from-text` or `ai_parser.py` yet (stage 6); coverage was not re-measured.
  - Lessons taught: the model's output is untrusted, so our own code (Pydantic) validates it and the model does not check itself; rules are repeated in the prompt (fewer errors) and in Pydantic (a guarantee); tokens and credits vs. the key; `load_dotenv()` does not override an environment variable that is already set.
- Stage 6: tests for the AI code (branches `ai-tests` and `ai-evals`). **51 tests pass in total** (35 old + 16 new).
  - Mock tests replace `ai_parser.ask_model` with `monkeypatch.setattr`, so they are fast, free, run in CI and never need an API key. We patch `ask_model` and NOT `parse_task`, because `main.py` does `from app.ai_parser import parse_task` (a copied reference), so patching `ai_parser.parse_task` would not affect the endpoint and the real model could be called by accident.
  - `tests/test_ai_parser.py` (9 test runs): good answer (all fields checked as real `date`/`time` objects); six bad answers with `@pytest.mark.parametrize` and `pytest.param(..., id=...)` (not JSON, empty answer, missing title, empty title, bad category, impossible date), each must fall back to the plain task; model timeout (`anthropic.APITimeoutError` built with an `httpx.Request`); JSON wrapped in text/markdown fences is accepted. Helpers: `use_fake_answer`, `assert_is_fallback`, constants `SENTENCE`, `TODAY`.
  - `tests/test_from_text.py` (7 test runs, uses the `client` fixture): good answer is returned and really saved (`GET /tasks/{id}` equals the POST response; `due_time` comes back as `"19:00:00"`); fallback when the model raises; fallback on a non-JSON answer; text that is empty, only spaces, or 501 characters gives 422 and the model is NOT called (checked with a spy list `calls`, not with `raise AssertionError`, because `parse_task` catches every exception); exactly 500 characters is accepted. `use_fake_answer` is duplicated in the two test files (could move to `conftest.py` later).
  - Evals (`evals/examples.json` + `evals/run_evals.py`): the JSON is `{"today": "2026-11-30", "examples": [...]}` with 33 labeled sentences (`text`, `due_date`, `due_time`, `category`; `null` means none); the date is fixed so expected answers never change. `run_evals.py` deliberately does NOT call `parse_task` (its fallback would hide model failures): it calls `ask_model`, `extract_json` and `ParsedTask` directly, catching only `(anthropic.APIError, ValidationError)`, and prints a score for date, time, category and everything-right, plus the wrong examples. Run from the project root: `python -m evals.run_evals` (with `-m`, so that `from app...` works). It calls the real API (about a minute, a cent or less), manual only, never in CI; pytest does not collect it (`testpaths = tests`).
  - Prompt change after the baseline: the category line in `build_system_prompt` now defines each category (studies: courses, exams, assignments, lectures, university; work: a job, colleagues, clients, reports or meetings for work; home: everything else). Results (two identical runs each): baseline 32/33 everything right (category 32/33; the miss was "דוח פרויקט ביום שני בבוקר" labeled work), after the change 33/33. Date and time were 33/33 both times. The README has an "AI evaluation" section with this table.
  - Lessons taught: mock tests check OUR code, evals measure the MODEL's quality (a score, not pass/fail); an eval set written by the author is optimistic, so real mistakes found while using the app should be added to `examples.json` (planned for stage 8); do not tune the prompt for one sentence (overfitting); run evals twice to see the noise; ambiguous labels are judgment calls.
- Stage 7: the web UI (branches `web-ui` and `web-design`), plain HTML/CSS/JavaScript with no framework and no build step. **57 tests pass in total** (51 + 6 new).
  - Design: first built in Claude Design (a private artifact, https://claude.ai/artifact/4zgxw5s8YisQv7cKUZPhh2, two linked artboards), approved by the user after one revision round, then rebuilt by hand in CSS. Design language: Heebo font (Google Fonts link; falls back to system-ui offline), ground #F4F6FA, text #1B2433, accent #3B4BDB, category chips (studies #E4E9FF/#2A35A8, work #FFEBD6/#8A4300, home #DCF3E6/#17603A), 44-48px touch targets, max width 760px, `flex-wrap` so it works in a narrow window. Colors are CSS variables in `:root`.
  - `app/main.py` mounts `StaticFiles(directory=STATIC_DIR, html=True)` at "/" at the END of the file, so it does not swallow the API routes. The API itself did not change in stage 7.
  - Files in `app/static/`: `index.html` (the ADD page: AI sentence box to `POST /tasks/from-text`, manual form with title/date/time/category to `POST /tasks`, and a link "המשימות שלי" with an "N פתוחות" badge from `GET /tasks?done=false`), `my-tasks.html` (the LIST page; named so to avoid confusion with the `/tasks` API), `add.js`, `tasks.js`, `common.js` (shared `statusText`, `showStatus(text, isError)` and today's date in the header; it must load BEFORE the page script), `style.css` (shared by both pages).
  - `tasks.js`: loads all tasks once and filters in the browser (`filters = {when, status, category}` plus a date picker), sorts by date then time (no date or time goes last) and groups by day with headings (today / tomorrow / date, with the weekday from `toLocaleDateString("he-IL")`). The "when" values: all, today, tomorrow, week (today until Saturday), overdue (before today and not done), none (no date), date (a specific one). Dates are handled as "YYYY-MM-DD" strings (comparable as text) and built from local year/month/day, never with `toISOString()` (UTC) or `new Date("YYYY-MM-DD")` (parsed as UTC). Filter buttons use `data-filter`, `data-value` and `aria-pressed`. User text goes in with `textContent` (never `innerHTML`) to avoid XSS. A `sendRequest` helper returns true/false, errors show a red message with `showStatus(..., true)`, and `loadTasks` re-renders from the real state even when the request fails.
  - Tests: `tests/test_page.py` (6 runs): `GET /` is the add page and links to `my-tasks.html` and `style.css`; `/my-tasks.html` is served and links back; `/common.js`, `/add.js`, `/tasks.js` are served as JavaScript; `/style.css` as CSS. The filter logic is JavaScript and was checked manually; an automated browser test (e.g. Playwright) is an idea for stage 9.
  - Lessons taught: the roles of HTML/CSS/JS, `fetch` with async/await, the DOM, `textContent` vs `innerHTML`, flexbox, CSS variables, scripts share one global scope (a duplicate top-level `const` in a second script gives a `SyntaxError` and that whole file does not run; this happened with `statusText`), an empty `catch` hides real bugs (log with `console.error`), the browser caches static files (Ctrl+F5, or DevTools > Network > Disable cache), and the `favicon.ico` 404 in the console is harmless (an inline SVG `<link rel="icon">` silences it).
- Stage 8: everyday use on the user's own Windows computer (branches `persistent-db`, `background-launcher`, `autostart`, `installable-app`, `backup`). **65 tests pass in total** (57 + 8 new).
  - Real data is separate from dev data: `app/database.py` has `default_db_path()` (reads the `TASKS_DB_PATH` environment variable, default `tasks.db`) and `DB_PATH = default_db_path()` (still a module-level variable that tests replace); `init_db()` creates the parent folder. The real DB lives in `C:\Users\<user>\SmartTaskManager\` (`tasks.db`, `backups\`, `server.log`), deliberately NOT in `Documents` (OneDrive may sync it, and cloud sync and a live SQLite file do not mix). Dev runs use `tasks.db` in the project folder; tests use temporary DBs.
  - `run_app.py` (project root): sets `TASKS_DB_PATH` with `os.environ.setdefault` BEFORE uvicorn imports the app, changes to the project folder, redirects `sys.stdout` and `sys.stderr` to `server.log` (needed with `pythonw`, where they are `None`), makes a backup, then `uvicorn.run("app.main:app", host="127.0.0.1", port=8000, use_colors=False)`. It listens on 127.0.0.1 only (verified with `netstat`). The log file is opened with `with` (Ruff `SIM115`) and a failed backup is logged with `logger.exception` (Ruff `LOG015`: own logger, not the root logger) and never blocks startup.
  - `start_app.bat` starts `.venv\Scripts\pythonw.exe run_app.py` (no console window); `stop_app.bat` stops whatever listens on port 8000 (PowerShell `Get-NetTCPConnection`). There is NO `--reload`: after `git pull` or switching branches, stop and start the app. The background server runs the code of whatever branch is checked out in the project folder, so go back to `main` before restarting the computer. Stop the background app before running a dev server (same port 8000).
  - `install_autostart.ps1` registers the scheduled task `SmartTaskManager` (trigger: logon of the current user; action: `pythonw.exe run_app.py`; allowed on battery; `ExecutionTimeLimit` zero, because the default stops a task after 3 days). Remove with `Unregister-ScheduledTask -TaskName SmartTaskManager -Confirm:$false`. Verified by signing out and in, and by a full restart.
  - Installable app: `app/static/manifest.json` (`display` standalone, `start_url` and `scope` "/", Hebrew name, RTL) with `icon-192.png` and `icon-512.png`, plus `<link rel="manifest">`, `theme-color` and `rel="icon"` in both pages. Installed from Chrome ("Install page as app"). The icons are PNGs that Claude generated (blue rounded square with a white check mark).
  - Backup: `backup_db.py` has `make_backup(db_path, backup_dir, keep=30)`. It uses `sqlite3.Connection.backup()` (a consistent copy while the server runs; copying a live DB file can give a corrupt copy), refuses a missing DB (`sqlite3.connect` would silently create an empty one), names files `tasks_YYYY-MM-DD_HH-MM-SS.db` (sorting by name equals sorting by age) and keeps the newest 30. `run_app.py` makes one on every server start. `DATA_DIR` is defined in both `run_app.py` and `backup_db.py` (a known small duplication). A real restore drill was done (delete a task, stop the server, copy the latest backup over `tasks.db`, start): the task came back. Backups are on the same disk: they protect from mistakes, not from disk failure.
  - Tests: `tests/test_database.py` (3: default path, environment variable, `init_db` creates a missing folder), `tests/test_backup.py` (4: the backup opens and has the same tasks, the original is unchanged, a missing DB is an error and creates nothing, only the newest N are kept; the fake old files are dated 2000 so the test does not depend on the clock), and one more in `tests/test_page.py` (the manifest is valid and its icons are served as `image/png`; it caught missing icon files). The launcher scripts, the scheduler and the install-as-app step are checked manually.
  - README: a short "Run it on your computer" section; the user decided NOT to keep a separate `docs/everyday-use.md` (it is not in Git; do not link to it). The README is rewritten in stage 9 and must hold a short "Run it on your computer" section (start, autostart, where the data and backups are, a few lines on restore). The first draft was too long for a README.
  - Lessons taught: environment variables (`os.environ.get`, `setdefault`, `$env:` applies only to the current PowerShell window), dev vs real environment, `pythonw` and redirecting output to a log file, 127.0.0.1 vs 0.0.0.0, Task Scheduler (trigger, action, settings, the 3-day default limit), a web app manifest, why a live SQLite file must be copied with `backup()`, a backup counts only after a restore drill, and `<placeholders>` in commands must be replaced including the angle brackets (PowerShell: "The '<' operator is reserved").
  - Ongoing (from now on): real AI mistakes found in daily use are added to `evals/examples.json` with the correct answer, and the evals are re-run to see whether the score drops.
- All commit messages are in English. The README has an "Ideas for the future" section about user-defined categories (possible extension after stage 9); the three fixed categories stay for now.

Branch workflow (from stage 5 onward, every feature): `git switch main` then `git pull`, `git switch -c <short-name>`, work and commit, `git push -u origin <short-name>` (first push of the branch), open a Pull Request on GitHub, wait for the "Tests" check to be green, merge and delete the branch, then `git switch main` and `git pull` and `git branch -d <short-name>`. Never merge a PR whose checks are red.

Not built yet: polish + README + interview prep (stage 9), an automated browser test of the UI (idea, e.g. Playwright), Docker (optional).

Plan change on 2026-11-20 (approved by the user): two stages were added after the AI tests. Stage order is now 5 AI feature, 6 AI tests (mocks + evals), 7 web UI, 8 everyday use on the user's own Windows computer, 9 polish + README + interview prep (was stage 7). The user decided to run the app ONLY on their own computer for now, at no cost. Cloud hosting (access from phone/any device) is postponed to "ideas for later" because it is more complex and the user does not want to pay for it; when it comes up, it needs login, persistent storage (free hosts often wipe the disk, so plain SQLite is not enough), and a fresh check of free hosting options.

Notes from stage 5 (still valid for later stages):
- The API key lives in `.env` loaded with `python-dotenv`. Check that `.env` is in `.gitignore` BEFORE creating the file, and never commit it. The user should set a low monthly spend limit (about 5 USD) in the Claude Platform.
- New libraries (`anthropic`, `python-dotenv`) must be added to `requirements.txt` (UTF-8), so CI can install them.
- CI has no secrets and must never call the real API: tests for the AI code use mocks (`monkeypatch`); evals are manual only.
- Make the repo public only after verifying no key or secret was ever committed (decision before stage 9; only relevant for showing the code, the app itself stays on the user's computer).

Open item: confirm `.gitignore` contains `__pycache__/`, `.pytest_cache/`, `.coverage`, `htmlcov/`, `.vscode/` and `tasks.db`.

Environment notes (the user is on Windows, PowerShell, project at `C:\biu\project`):
- Activate the venv with `.venv\Scripts\Activate.ps1` (a `(.venv)` prefix must show in the prompt). PowerShell's execution policy was already set with `Set-ExecutionPolicy -Scope CurrentUser -ExecutionPolicy RemoteSigned`.
- Ruff rules seen so far: `BLE001` (do not catch a blind `Exception`; allowed when the error is logged with `exc_info=True`, as in `ai_parser.py`; in `run_evals.py` catch specific errors instead), `I001` (import order and two blank lines after the imports; `python -m ruff check . --fix` is safe for it, but never use `--unsafe-fixes`), `F841` (unused variable), `SIM115` (open files with `with`), `LOG015` (use `logging.getLogger(__name__)` and `logger.exception`, not the root logger).
- When pasting code, check the indentation: a top-level line pasted with leading spaces ends up inside the previous function (this caused a `NameError` for `SENTENCE` in the tests).
- `ruff check .` also checks the untracked scratch files `try_*.py` in the project root (Ruff flagged one: use `from app import ai_parser`, and bind loop variables with default arguments). These files are never committed.
- A Windows Application Control policy blocked `pytest.exe` once ("has blocked this file"). Prefer the `python -m` forms, which work: `python -m pytest`, `python -m ruff check .`, `python -m uvicorn app.main:app --reload`, `python -m pip install ...`. Never disable Smart App Control or antivirus to work around it. CI on Linux uses the plain commands.
- Write `requirements.txt` as UTF-8: `python -m pip freeze | Out-File -Encoding utf8 requirements.txt` (plain `>` in some PowerShell versions writes UTF-16).
- Always run commands from the project root (`C:\biu\project`), never from inside `app/`: the relative path `tasks.db` would otherwise create a second, empty DB file in the wrong folder.
- Server: `uvicorn app.main:app --reload`; interactive docs at `http://127.0.0.1:8000/docs`. Stop it with Ctrl+C inside the terminal.
- Tests: `python -m pytest` (or `-v`); coverage: `python -m pytest --cov=app --cov-report=term-missing`. Open the HTML coverage report with `start htmlcov\index.html`, not by typing a path in the browser's address bar.
- If the table schema changes during development, delete `tasks.db` (with the server stopped) and let `init_db()` recreate it; `CREATE TABLE IF NOT EXISTS` does not alter an existing table.
- VS Code must use the `.venv` interpreter (Ctrl+Shift+P, then "Python: Select Interpreter", or enter `C:\biu\project\.venv\Scripts\python.exe`) or Pylance shows false "could not be resolved" warnings. The folder open in VS Code should be `C:\biu\project`.
- Always commit with `git commit -m "message"`. A bare `git commit` opens Vim; exit with Esc then `:q!`. `git log` and `git diff` open a pager; exit with `q` (or use `git --no-pager ...`).
- SAVE BEFORE COMMIT: twice a file was committed empty (`models.py`, then `tests.yml`) because the pasted content was not saved yet. A clean `git status` does not prove the editor content is saved. Before every `git add`: no white dot on the editor tab (Ctrl+S, or enable File > Auto Save), `git status` shows `modified`, and for new files check the size is above 0 (`(Get-Item path).Length`).
- Browser DevTools: F12 (on laptops often Fn+F12), or Ctrl+Shift+I, or right-click > Inspect; the Console tab shows JavaScript errors. After editing a static file press Ctrl+F5 (or keep DevTools open with Network > Disable cache), otherwise the browser may run an old copy of the file.
- In commands that Claude writes, `<name>` is a placeholder: replace it INCLUDING the angle brackets (typing `<` in PowerShell gives "The '<' operator is reserved"). `$env:NAME = ...` sets an environment variable only for the current PowerShell window; remove it with `Remove-Item Env:NAME`.

## How to work with this user

- See "כללי עבודה" above. In addition: prefer simple, working code over clever or feature-complete code, and each stage ends with a working version pushed to GitHub.
- Stage 2 deliberately uses **hand-written SQL with `sqlite3`**, not an ORM like SQLAlchemy, so the user learns SELECT/INSERT/UPDATE/DELETE directly.
- From stage 4 onward: one branch per feature, merged to main via Pull Request after CI passes.

## Planned stack

Python 3.12, FastAPI + uvicorn, Pydantic, SQLite, PyTest (+ `pytest-cov`, FastAPI `TestClient`), Ruff, GitHub Actions, Claude API (a fast/cheap model such as Haiku) with `python-dotenv`. Dependencies go in `requirements.txt`; a `.venv` virtual environment is used.

## Planned commands (`uvicorn app.main:app --reload`, `pytest`, `pytest --cov=app` and `ruff check .` are verified as of stage 4; on the user's Windows machine use the `python -m ...` forms; the rest are not yet verified)

```bash
python -m venv .venv                  # create the virtualenv
pip install -r requirements.txt
uvicorn app.main:app --reload         # run the server; interactive docs at /docs
pytest                                # run all tests (goal: 15+ API tests, 80%+ coverage)
pytest tests/test_tasks.py::test_name # run a single test
pytest --cov=app                      # coverage
ruff check .                          # lint
python -m evals.run_evals             # AI quality evals: calls the real model, costs money, run manually only (from the project root)
.\start_app.bat                       # Windows: run the app in the background (real data folder); .\stop_app.bat stops it
.\install_autostart.ps1               # Windows: start the app automatically at logon (once)
python backup_db.py                   # Windows: back up the real DB now (also done at every start)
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
  - **Mock tests** (`tests/test_ai_parser.py`, `tests/test_from_text.py`): replace the LLM call via `monkeypatch`. They run in CI and never hit the real API.
  - **Evals** (`evals/examples.json` + `evals/run_evals.py`): 33 labeled sentences scored against the real model (date, time, category). Manual only, never in CI.
- `.github/workflows/tests.yml`: CI runs `pytest` and Ruff on every push.
- `app/static/` (stage 7, built; see the stage 7 notes above): two pages (`index.html` = add, `my-tasks.html` = list) with `add.js`, `tasks.js`, `common.js` and `style.css`, served by FastAPI via `StaticFiles` so `http://127.0.0.1:8000/` opens the add page. Right-to-left (Hebrew), works in a narrow window, shows clear error messages, tested with `tests/test_page.py`.
- Stage 8 (everyday use, local only; built, see the stage 8 notes above): `run_app.py` + `start_app.bat` + `stop_app.bat` run uvicorn in the background on `127.0.0.1` without `--reload` and without a console window (using `pythonw` and `python -m`, because Windows Application Control blocks some `.exe` files in `.venv\Scripts`); the real DB path comes from `TASKS_DB_PATH`; `install_autostart.ps1` registers the Task Scheduler task; the page is installable as a Chrome/Edge app; `backup_db.py` makes safe backups.

## Secrets

The Anthropic API key lives in `.env`, loaded with `python-dotenv`. `.env` and `.venv` must be in `.gitignore`. If a key is ever committed, it must be revoked immediately.
