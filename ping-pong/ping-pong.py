import os
from http.server import BaseHTTPRequestHandler, HTTPServer

CONST_HOST = "0.0.0.0"
CONST_DEFAULT_PORT = "8080"
CONST_DEFAULT_FILE = "/pv/pingpong.txt"

port = int(os.environ.get("PORT", CONST_DEFAULT_PORT))
file_path = os.environ.get("FILE", CONST_DEFAULT_FILE)


def load_counter():
    try:
        with open(file_path) as f:
            return int(f.read().strip() or 0)
    except FileNotFoundError:
        return 0


def save_counter(value):
    # Write to a temporary file and swap it in, so a reader never sees a half-written file
    tmp_path = file_path + ".tmp"
    with open(tmp_path, "w") as f:
        f.write(str(value))
    os.replace(tmp_path, file_path)


# Continue from the value in the persistent volume, if there is one
counter = load_counter()


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        global counter

        if self.path == "/pingpong":
            body = f"pong {counter}".encode()
            counter += 1
            save_counter(counter)

            self.send_response(200)
            self.send_header("Content-Type", "text/plain")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
        else:
            self.send_error(404)


if __name__ == "__main__":
    os.makedirs(os.path.dirname(file_path), exist_ok=True)
    print(f"Server started on port {port}", flush=True)
    HTTPServer((CONST_HOST, port), Handler).serve_forever()
