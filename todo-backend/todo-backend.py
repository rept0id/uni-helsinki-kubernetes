import os
import threading
from typing import Annotated

from fastapi import FastAPI
from pydantic import BaseModel, StringConstraints

CONST_HOST = "0.0.0.0"
CONST_DEFAULT_PORT = "8080"
CONST_TODO_MAX_LENGTH = 140

app = FastAPI()
port = int(os.environ.get("PORT", CONST_DEFAULT_PORT))

# In memory for now, so the todos are lost when the pod restarts
todos = []
todos_lock = threading.Lock()


class NewTodo(BaseModel):
    text: Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=CONST_TODO_MAX_LENGTH)]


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
    uvicorn.run(app, host=CONST_HOST, port=port)
