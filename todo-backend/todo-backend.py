import json
import os
import time
from typing import Annotated

import psycopg
from fastapi import FastAPI
from fastapi.exception_handlers import request_validation_exception_handler
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from pydantic import BaseModel, StringConstraints

app = FastAPI()

# No defaults on purpose: everything is set in manifests/, and a missing one fails on startup
host = os.environ["HOST"]
port = int(os.environ["PORT"])
todo_max_length = int(os.environ["TODO_MAX_LENGTH"])
log_text_max_length = int(os.environ["LOG_TEXT_MAX_LENGTH"])
database_retry_seconds = int(os.environ["DATABASE_RETRY_SECONDS"])
database = {
    "host": os.environ["PGHOST"],
    "port": os.environ["PGPORT"],
    "dbname": os.environ["PGDATABASE"],
    "user": os.environ["PGUSER"],
    "password": os.environ["PGPASSWORD"],
    "connect_timeout": os.environ["PGCONNECT_TIMEOUT"],
}


class NewTodo(BaseModel):
    text: Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=todo_max_length)]


def log_todo(event, text):
    # JSON keeps the text in one line, so a todo can't fake other log lines. Very long texts are cut
    shown = json.dumps(text[:log_text_max_length], ensure_ascii=False).encode("utf-8", "replace").decode()
    print(f"{event} ({len(text)} characters): {shown}", flush=True)


def connect():
    # One connection per request, so the app recovers by itself when the database restarts
    return psycopg.connect(**database)


def create_table():
    with connect() as connection:
        connection.execute(
            "CREATE TABLE IF NOT EXISTS todos (id int GENERATED ALWAYS AS IDENTITY PRIMARY KEY, text text NOT NULL)"
        )


def wait_for_database():
    while True:
        try:
            create_table()
            return
        except psycopg.OperationalError as e:
            print(f"Database is not ready, retrying: {e}", flush=True)
            time.sleep(database_retry_seconds)


@app.exception_handler(psycopg.Error)
def database_error(request, e):
    print(f"Database error: {e}", flush=True)
    return JSONResponse({"detail": "Database not available"}, status_code=503)


@app.exception_handler(RequestValidationError)
async def invalid_todo(request, e):
    # The todos that are not allowed never reach create_todo, so they are logged here
    reason = ", ".join(error["msg"] for error in e.errors())
    text = e.body.get("text") if isinstance(e.body, dict) else e.body
    log_todo(f"Todo rejected, {reason}", text if isinstance(text, str) else str(text))
    return await request_validation_exception_handler(request, e)


@app.get("/todos")
def get_todos():
    with connect() as connection:
        rows = connection.execute("SELECT id, text FROM todos ORDER BY id").fetchall()
    return [{"id": row[0], "text": row[1]} for row in rows]


@app.post("/todos", status_code=201)
def create_todo(new_todo: NewTodo):
    log_todo("Todo received", new_todo.text)
    with connect() as connection:
        row = connection.execute("INSERT INTO todos (text) VALUES (%s) RETURNING id, text", (new_todo.text,)).fetchone()
    print(f"Todo saved, id {row[0]}", flush=True)
    return {"id": row[0], "text": row[1]}


if __name__ == "__main__":
    import uvicorn
    wait_for_database()
    print(f"Server started on port {port}", flush=True)
    uvicorn.run(app, host=host, port=port)
