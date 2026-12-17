"""Entry point for the Task Tracker API.

Run locally with:
    uvicorn app.main:app --reload
Then open http://127.0.0.1:8000/docs for the interactive API docs.
"""

from fastapi import FastAPI

# `app` is the object uvicorn looks for. The title and version
# show up on the auto-generated /docs page.
app = FastAPI(title="Task Tracker API", version="0.1.0")


@app.get("/health")
def health() -> dict[str, str]:
    """Liveness check.

    Load balancers and Azure App Service call an endpoint like this to
    confirm the app is up. It must be cheap and never touch a database.
    """
    return {"status": "ok", "version": app.version}
