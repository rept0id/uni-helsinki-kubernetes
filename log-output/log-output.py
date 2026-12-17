import json
import os
import threading
import time
import uuid
from datetime import datetime, timezone
from http.server import BaseHTTPRequestHandler, HTTPServer

CONST_HOST = "0.0.0.0"
CONST_DEFAULT_PORT = "8080"

port = int(os.environ.get("PORT", CONST_DEFAULT_PORT))

# Created once on startup and kept in memory
random_string = str(uuid.uuid4())


def get_status():
    return {
        "timestamp": str(datetime.now(timezone.utc)),
        "random_string": random_string,
    }


def log_loop():
    while True:
        status = get_status()

        # Flush is needed. Without this, output may be buffered and you may not see it !
        print(status["timestamp"], ':', status["random_string"], flush=True)

        time.sleep(5)


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path == "/" or self.path == "/status":
            body = json.dumps(get_status()).encode()
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
        else:
            self.send_error(404)

    def log_message(self, format, *args):
        pass  # Keep the logs clean: only the timestamp lines


if __name__ == "__main__":
    # Logging runs in the background, the web server in the foreground
    threading.Thread(target=log_loop, daemon=True).start()

    print(f"Server started on port {port}", flush=True)
    HTTPServer((CONST_HOST, port), Handler).serve_forever()
