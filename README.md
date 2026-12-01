# Smart Task Manager

![Tests](https://github.com/yuval-zur/smart-task-manager/actions/workflows/tests.yml/badge.svg)

A task management website built with Python and FastAPI, with automated tests (PyTest + GitHub Actions CI)
and an AI feature that turns a free-text sentence like "submit the calculus assignment Thursday morning" into a structured task with a date and time.

## AI evaluation

`POST /tasks/from-text` turns a free-text sentence (Hebrew or English) into a task using Claude Haiku. It is tested in two ways:

- **Mock tests** (`tests/`): the model call is replaced with fake answers, so they are fast, free, run in CI and never need an API key.
- **Evals** (`evals/`): 33 labeled sentences scored against the real model. Run manually with `python -m evals.run_evals` (costs a few cents at most). The script bypasses the fallback so model failures are counted, not hidden.

| Prompt version | Date | Time | Category | Everything right |
| --- | --- | --- | --- | --- |
| Baseline | 33/33 | 33/33 | 32/33 | 32/33 |
| With category definitions | 33/33 | 33/33 | 33/33 | 33/33 |

Each version was run twice with identical results. The examples were written by the author, so the score is an optimistic estimate; real mistakes found while using the app should be added to `evals/examples.json`.

## Ideas for the future

- **User-defined categories:** let the user create, rename and delete their own categories instead of the three fixed ones (studies, work, home). This would add a `categories` table and new `/categories` endpoints, and the AI parser would receive the user's current category list with each request.