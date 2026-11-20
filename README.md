# Smart Task Manager

![Tests](https://github.com/yuval-zur/smart-task-manager/actions/workflows/tests.yml/badge.svg)

A task management website built with Python and FastAPI, with automated tests (PyTest + GitHub Actions CI)
and an AI feature that turns a free-text sentence like "submit the calculus assignment Thursday morning" into a structured task with a date and time.

## Ideas for the future

- **User-defined categories:** let the user create, rename and delete their own categories instead of the three fixed ones (studies, work, home). This would add a `categories` table and new `/categories` endpoints, and the AI parser would receive the user's current category list with each request.