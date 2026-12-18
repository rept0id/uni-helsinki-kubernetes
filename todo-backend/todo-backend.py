import os
import threading
from typing import Annotated

from fastapi import FastAPI
from pydantic import BaseModel, StringConstraints

app = FastAPI()

# No defaults on purpose: everything is set in manifests/, and a missing one fails on startup
host = os.environ["HOST"]
port = int(os.environ["PORT"])
todo_max_length = int(os.environ["TODO_MAX_LENGTH"])

# In memory for now, so the todos are lost when the pod restarts
todos = []
todos_lock = threading.Lock()


class NewTodo(BaseModel):
    text: Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=todo_max_length)]


@app.get("/todos")
def get_todos():
    return todos


@app.post("/todos", status_code=201)
def create_todo(new_todo: NewTodo):
    with todos_lock:
        todo = {"id": len(todos) + 1, "text": new_todo.text}
        todos.append(todo)
    return todo


if __name__ == "__main__":
    import uvicorn
    print(f"Server started on port {port}", flush=True)
    uvicorn.run(app, host=host, port=port)
