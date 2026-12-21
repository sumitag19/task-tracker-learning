import logging

from fastapi import Depends, FastAPI, Request
from fastapi.responses import JSONResponse 
from app.models import Task, TaskCreate, TaskUpdate  # NEW: the order forms

from app.auth import get_claims, require_role

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(name)s: %(message)s",
)

logger = logging.getLogger(__name__)
logger.info("Task Tracker App starting")

app = FastAPI(title="Task Tracker API", version="0.1.0")

# NEW: our "storage shelf". A plain Python list that lives in memory.
# It's wiped every time the server restarts. A real database comes in phase 4.
tasks: list[Task] = []
next_id = 1  # the next id to hand out; only ever increases



@app.get("/whoami")
def whoami(claims: dict = Depends(get_claims)):
    return {"appid": claims.get("appid"), "roles": claims.get("roles", [])}


class TaskNotFoundError(Exception):
    def __init__(self, task_id: int):
        self.task_id = task_id
        super().__init__(f"Task {task_id} not found")


class DuplicateTaskError(Exception):
    def __init__(self, title: str):
        self.title = title
        super().__init__(f"Task cannot be created with same title {title}")

@app.exception_handler(DuplicateTaskError)
async def handle_duplicate_task(request: Request, exc: DuplicateTaskError):
    logger.warning("Task cannot be created with same title %s", exc.title)
    return JSONResponse(status_code=409, content={"detail": "A task with this title already exists"})

class TaskAlreadyDoneError(Exception):
    def __init__(self, task_id: int):
        self.task_id = task_id
        super().__init__(f"Task {task_id} is completed and cannot be changed")

@app.exception_handler(TaskAlreadyDoneError)
async def handle_task_already_done(request: Request, exc: TaskAlreadyDoneError):
    logger.warning("Task %s is completed and cannot be changed", exc.task_id)
    return JSONResponse(status_code=409, content={"detail": "Completed tasks cannot be changed"})


def find_task(task_id: int) -> Task:
    for task in tasks:
        if task.id == task_id:
            return task
    raise TaskNotFoundError(task_id)

@app.exception_handler(TaskNotFoundError)
async def handle_task_not_found(request: Request, exc: TaskNotFoundError):
    logger.warning("Task %s not found", exc.task_id)
    return JSONResponse(status_code=404, content={"detail": "Task not found"})



@app.exception_handler(Exception)
async def handle_unexpected_error(request: Request, exc: Exception):
    logger.exception("Unhandled error on %s %s", request.method, request.url.path)
    return JSONResponse(status_code=500, content={"detail":"Internal Server Error"})


@app.get("/health")
def health() -> dict[str, str]:
    """Liveness check. Returns status and app version."""
    return {"status": "ok", "version": app.version}




# NEW: create a task
@app.post("/tasks", status_code=201,dependencies=[Depends(require_role("Tasks.Write"))])
def create_task(new_task: TaskCreate) -> Task:
    global next_id
    tasknew = Task(id=next_id, **new_task.model_dump())
    for task in tasks:
        if task.title.lower() == tasknew.title.lower():
            raise DuplicateTaskError(tasknew.title)    
    next_id = next_id + 1
    tasks.append(tasknew)
    logger.info("Task Created: id=%s title=%s", tasknew.id, tasknew.title)
    return tasknew


# NEW: list all tasks
@app.get("/tasks", dependencies=[Depends(require_role("Tasks.Read"))])
def list_tasks(done: bool | None = None) -> list[Task]:
    if done is None:
        return tasks
    return [task for task in tasks if task.done == done]


# @app.get("/tasks/{task_id}")
# def get_task(task_id: int) -> Task:
#     for task in tasks:
#         if task.id == task_id:
#             return task
#     logger.warning("Task %s not found",task_id)    
#     raise HTTPException(status_code=404, detail="Task not found")

@app.get("/tasks/{task_id}", dependencies=[Depends(require_role("Tasks.Read"))])
def get_task(task_id: int) -> Task:
    return find_task(task_id)

# @app.delete("/tasks/{task_id}", status_code=204)
# def delete_task(task_id: int) -> None:
#     for task in tasks:
#         if task.id == task_id:
#             tasks.remove(task)
#             return
#     raise HTTPException(status_code=404, detail="Task not found")

@app.delete("/tasks/{task_id}", status_code=204,dependencies=[Depends(require_role("Tasks.Write"))])
def delete_task(task_id: int) -> None:
    task = find_task(task_id)
    tasks.remove(task)

# @app.patch("/tasks/{task_id}")
# def update_task(task_id: int, update: TaskUpdate) -> Task:
#     for task in tasks:
#         if task.id == task_id:
#             if update.title is not None:
#                 task.title = update.title
#             if update.done is not None:
#                 task.done = update.done
#             return task
#     raise HTTPException(status_code=404, detail="Task not found")

@app.patch("/tasks/{task_id}",dependencies=[Depends(require_role("Tasks.Write"))])
def update_task(task_id: int, update: TaskUpdate) -> Task:
    task = find_task(task_id)
    if task.done:
        raise TaskAlreadyDoneError(task_id)

    for other in tasks:
        if update.title is not None and update.title.lower() == other.title.lower() and task_id != other.id:
            raise DuplicateTaskError(update.title)        
    
    if update.title is not None:
        task.title = update.title
    if update.done is not None:
        task.done = update.done
    return task

# @app.get("/boom")
# def boom():
#     return 1 / 0