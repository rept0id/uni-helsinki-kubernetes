import os
from http.server import BaseHTTPRequestHandler, HTTPServer

CONST_HOST = "0.0.0.0"
CONST_DEFAULT_PORT = "8080"
CONST_DEFAULT_FILE = "/shared/log.txt"

port = int(os.environ.get("PORT", CONST_DEFAULT_PORT))
file_path = os.environ.get("FILE", CONST_DEFAULT_FILE)


def read_file():
    try:
        with open(file_path) as f:
            return f.read()
    except FileNotFoundError:
        return ""  # The writer has not written anything yet


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path == "/" or self.path == "/status":
            body = read_file().encode()
            self.send_response(200)
            self.send_header("Content-Type", "text/plain; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
        else:
            self.send_error(404)


if __name__ == "__main__":
    print(f"Server started on port {port}", flush=True)
    HTTPServer((CONST_HOST, port), Handler).serve_forever()
