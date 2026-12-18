import html
import os
import signal
import threading
import time
import urllib.request

from fastapi import BackgroundTasks, FastAPI
from fastapi.responses import FileResponse, HTMLResponse, Response

app = FastAPI()

# No defaults on purpose: everything is set in manifests/, and a missing one fails on startup
host = os.environ["HOST"]
port = int(os.environ["PORT"])
image_dir = os.environ["IMAGE_DIR"]
image_url = os.environ["IMAGE_URL"]
image_max_age = int(os.environ["IMAGE_MAX_AGE_SECONDS"])
image_fetch_timeout = int(os.environ["IMAGE_FETCH_TIMEOUT_SECONDS"])
todos_url = os.environ["TODOS_URL"]
todo_max_length = int(os.environ["TODO_MAX_LENGTH"])

image_path = os.path.join(image_dir, "image.jpg")

# Only one download at a time
fetch_lock = threading.Lock()


def image_age():
    # The file's modification time is when it was downloaded, so it survives restarts
    return time.time() - os.path.getmtime(image_path)


def fetch_image():
    if not fetch_lock.acquire(blocking=False):
        return  # Another request is already downloading

    try:
        print(f"Fetching a new image from {image_url}", flush=True)
        os.makedirs(image_dir, exist_ok=True)

        # Download to a temporary file and swap it in, so a half-downloaded image is never served
        tmp_path = image_path + ".tmp"
        request = urllib.request.Request(image_url, headers={"User-Agent": "the-project"})
        with urllib.request.urlopen(request, timeout=image_fetch_timeout) as response, open(tmp_path, "wb") as f:
            f.write(response.read())
        os.replace(tmp_path, image_path)
    except Exception as e:
        print(f"Fetching the image failed, keeping the old one: {e}", flush=True)
    finally:
        fetch_lock.release()


INDEX_HTML = """<!DOCTYPE html>
<html>
  <head>
    <title>The project</title>
  </head>
  <body>
    <h1>The project</h1>
    <img src="/image" alt="Random picture" width="600">

    <h2>Todos</h2>
    <form id="todo-form" data-url="{{TODOS_URL}}">
      <input type="text" name="todo" maxlength="{{TODO_MAX_LENGTH}}" placeholder="New todo (max {{TODO_MAX_LENGTH}} characters)" required>
      <button type="submit">Send</button>
    </form>
    <p id="todo-error"></p>
    <ul id="todo-list"></ul>

    <p>DevOps with Kubernetes 2026</p>
    <form method="post" action="/shutdown">
      <button type="submit">Shut down the container (for testing)</button>
    </form>

    <script>
      // The Ingress sends this URL to the todo-backend service
      const form = document.getElementById("todo-form");
      const list = document.getElementById("todo-list");
      const error = document.getElementById("todo-error");

      async function request(options) {
        const response = await fetch(form.dataset.url, options);
        if (!response.ok) throw new Error(`status ${response.status}`);
        return response.json();
      }

      async function loadTodos() {
        const todos = await request();
        list.replaceChildren(...todos.map((todo) => {
          const item = document.createElement("li");
          item.textContent = todo.text; // textContent, so HTML in a todo is not executed
          return item;
        }));
      }

      async function run(action, failureMessage) {
        try {
          await action();
          error.textContent = "";
        } catch (e) {
          error.textContent = `${failureMessage} (${e.message})`;
        }
      }

      form.addEventListener("submit", async (event) => {
        event.preventDefault();
        await run(async () => {
          await request({
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ text: form.elements.todo.value }),
          });
          form.reset();
          await loadTodos();
        }, "Could not save the todo");
      });

      run(loadTodos, "Could not load the todos");
    </script>
  </body>
</html>
"""


@app.get("/", response_class=HTMLResponse)
def index():
    return (
        INDEX_HTML
        .replace("{{TODOS_URL}}", html.escape(todos_url))
        .replace("{{TODO_MAX_LENGTH}}", str(todo_max_length))
    )


@app.get("/image")
def image(background_tasks: BackgroundTasks):
    if not os.path.exists(image_path):
        # First run: nothing cached yet, so wait for the download
        fetch_image()
        if not os.path.exists(image_path):
            return Response("Image not available", status_code=503)
    elif image_age() > image_max_age:
        # Expired: serve the old image this one last time, and download a new one for the next request
        background_tasks.add_task(fetch_image)

    # no-store: the browser must ask every time, so it sees when the image changes
    return FileResponse(image_path, media_type="image/jpeg", headers={"Cache-Control": "no-store"})


def shutdown():
    print("Shutting down (requested)", flush=True)
    os.kill(os.getpid(), signal.SIGTERM)


@app.post("/shutdown")
def shutdown_endpoint(background_tasks: BackgroundTasks):
    # For testing: stop the container, Kubernetes restarts it, and the cached image should still be there
    background_tasks.add_task(shutdown)
    return HTMLResponse('<p>Shutting down... <a href="/">Back</a> (reload in a few seconds)</p>')


if __name__ == "__main__":
    import uvicorn
    print(f"Server started on port {port}", flush=True)
    uvicorn.run(app, host=host, port=port)
