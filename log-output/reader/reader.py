import os
import urllib.request
from http.server import BaseHTTPRequestHandler, HTTPServer

CONST_HOST = "0.0.0.0"
CONST_DEFAULT_PORT = "8080"
CONST_DEFAULT_FILE = "/shared/log.txt"
CONST_DEFAULT_INFORMATION_FILE = "/config/information.txt"
CONST_DEFAULT_PINGS_URL = "http://ping-pong-svc:3456/pings"
CONST_PINGS_TIMEOUT_SECONDS = 3

port = int(os.environ.get("PORT", CONST_DEFAULT_PORT))
file_path = os.environ.get("FILE", CONST_DEFAULT_FILE)
information_file_path = os.environ.get("INFORMATION_FILE", CONST_DEFAULT_INFORMATION_FILE)
message = os.environ.get("MESSAGE", "")
pings_url = os.environ.get("PINGS_URL", CONST_DEFAULT_PINGS_URL)


def read_last_line():
    try:
        with open(file_path) as f:
            lines = f.read().splitlines()
            return lines[-1] if lines else ""
    except FileNotFoundError:
        return ""  # The writer has not written anything yet


def read_information():
    try:
        with open(information_file_path) as f:
            return f.read().strip()
    except FileNotFoundError:
        return ""  # The ConfigMap is not mounted


def fetch_pings():
    try:
        with urllib.request.urlopen(pings_url, timeout=CONST_PINGS_TIMEOUT_SECONDS) as response:
            return int(response.read())
    except (OSError, ValueError) as e:
        # Ping-pong is down or not ready, still show the log line
        print(f"Could not get pings from {pings_url}: {e}", flush=True)
        return "unavailable"


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path == "/" or self.path == "/status":
            text = (
                f"file content: {read_information()}\n"
                f"env variable: MESSAGE={message}\n"
                f"{read_last_line()}.\n"
                f"Ping / Pongs: {fetch_pings()}\n"
            )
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
