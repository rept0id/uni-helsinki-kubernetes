import os

from fastapi import FastAPI

CONST_HOST = "0.0.0.0"
CONST_DEFAULT_PORT = "8080"

app = FastAPI()
port = int(os.environ.get("PORT", CONST_DEFAULT_PORT))

if __name__ == "__main__":
    import uvicorn
    print(f"Server started on port {port}")
    uvicorn.run(app, host=CONST_HOST, port=port)
