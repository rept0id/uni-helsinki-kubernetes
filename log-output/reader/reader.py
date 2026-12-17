import os
from http.server import BaseHTTPRequestHandler, HTTPServer

CONST_HOST = "0.0.0.0"
CONST_DEFAULT_PORT = "8080"
CONST_DEFAULT_FILE = "/shared/log.txt"
CONST_DEFAULT_PINGPONG_FILE = "/pv/pingpong.txt"

port = int(os.environ.get("PORT", CONST_DEFAULT_PORT))
file_path = os.environ.get("FILE", CONST_DEFAULT_FILE)
pingpong_file_path = os.environ.get("PINGPONG_FILE", CONST_DEFAULT_PINGPONG_FILE)


def read_last_line():
    try:
        with open(file_path) as f:
            lines = f.read().splitlines()
            return lines[-1] if lines else ""
    except FileNotFoundError:
        return ""  # The writer has not written anything yet


def read_pingpongs():
    try:
        with open(pingpong_file_path) as f:
            return int(f.read().strip() or 0)
    except FileNotFoundError:
        return 0  # Ping-pong has not been called yet


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path == "/" or self.path == "/status":
            text = f"{read_last_line()}.\nPing / Pongs: {read_pingpongs()}\n"
            body = text.encode()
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
