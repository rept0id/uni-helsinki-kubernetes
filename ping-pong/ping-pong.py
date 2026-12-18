import os
from http.server import BaseHTTPRequestHandler, HTTPServer

CONST_HOST = "0.0.0.0"
CONST_DEFAULT_PORT = "8080"

port = int(os.environ.get("PORT", CONST_DEFAULT_PORT))

# Kept in memory, so it starts over when the pod restarts
counter = 0


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        global counter

        if self.path == "/pingpong":
            text = f"pong {counter}"
            counter += 1
            self.send_text(text)
        elif self.path == "/pings":
            # Only reports the count, doesn't increase it. Called by "Log output"
            self.send_text(str(counter))
        else:
            self.send_error(404)

    def send_text(self, text):
        body = text.encode()
        self.send_response(200)
        self.send_header("Content-Type", "text/plain")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)


if __name__ == "__main__":
    print(f"Server started on port {port}", flush=True)
    HTTPServer((CONST_HOST, port), Handler).serve_forever()
