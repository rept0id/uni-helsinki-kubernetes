import os

from fastapi import FastAPI
from fastapi.responses import HTMLResponse

CONST_HOST = "0.0.0.0"
CONST_DEFAULT_PORT = "8080"

app = FastAPI()
port = int(os.environ.get("PORT", CONST_DEFAULT_PORT))


@app.get("/", response_class=HTMLResponse)
def index():
    return """<!DOCTYPE html>
<html>
  <head>
    <title>The project</title>
  </head>
  <body>
    <h1>The project</h1>
    <p>Hello from Kubernetes!</p>
  </body>
</html>
"""

if __name__ == "__main__":
    import uvicorn
    print(f"Server started on port {port}")
    uvicorn.run(app, host=CONST_HOST, port=port)
