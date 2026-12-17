# Task Tracker (learning project)

A small REST API for managing tasks, built step by step to practise real-world
development: Python, Git, testing, Docker, Azure and system design.

## Quick start (Windows, PowerShell)

```powershell
git clone https://github.com/sumitag19/task-tracker-learning.git
cd task-tracker-learning
py -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
uvicorn app.main:app --reload      # then open http://127.0.0.1:8000/docs
pytest                             # in a second terminal, with the venv active
```

## Project layout

```
app/
  main.py        FastAPI app and routes
tests/
  test_health.py tests, run with pytest
requirements.txt pinned dependencies
.gitignore       files Git should never track
```

## Learning roadmap

### Phase 1: Python and Git basics
- [x] Skeleton: FastAPI app, `/health` endpoint, first test
- [ ] Task model with Pydantic (id, title, done, created_at)
- [ ] CRUD endpoints: create, list, get, update, delete tasks (in-memory store)
- [ ] Tests for every endpoint, including error cases (404, 422)
- [ ] Git: feature branches, small commits, pull requests, reviewing a diff

### Phase 2: Advanced Git
- [ ] Merge vs rebase, and resolving a merge conflict
- [ ] Interactive rebase to clean up history (squash, reword)
- [ ] `git cherry-pick` a fix onto another branch
- [ ] `git revert` vs `git reset` (soft, mixed, hard)
- [ ] Recovering "lost" commits with `git reflog`
- [ ] Tags and releases

### Phase 3: Packaging and the cloud
- [ ] Dockerfile and running the API in a container
- [ ] GitHub Actions: run tests on every pull request
- [ ] Deploy to Azure App Service
- [ ] Configuration via environment variables

### Phase 4: Real-world design
- [ ] Persist tasks in a database (SQLite, then Azure Database for PostgreSQL)
- [ ] Caching
- [ ] Authentication
- [ ] Design docs and architecture decision records (ADRs)
