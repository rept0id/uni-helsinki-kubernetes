import os
import time
from http.server import BaseHTTPRequestHandler, HTTPServer

import psycopg

CONST_HOST = "0.0.0.0"
CONST_DEFAULT_PORT = "8080"
CONST_DATABASE_RETRY_SECONDS = 2

port = int(os.environ.get("PORT", CONST_DEFAULT_PORT))


def connect():
    # No arguments: the PGHOST, PGUSER, PGPASSWORD... env variables are used (see manifests/deployment.yaml)
    # One connection per request, so the app recovers by itself when the database restarts
    return psycopg.connect()


def create_table():
    with connect() as connection:
        connection.execute("CREATE TABLE IF NOT EXISTS counter (id int PRIMARY KEY, value int NOT NULL)")
        # The counter is a single row, kept if it already exists
        connection.execute("INSERT INTO counter (id, value) VALUES (1, 0) ON CONFLICT DO NOTHING")


def wait_for_database():
    while True:
        try:
            create_table()
            return
        except psycopg.OperationalError as e:
            print(f"Database is not ready, retrying: {e}", flush=True)
            time.sleep(CONST_DATABASE_RETRY_SECONDS)


def read_counter():
    with connect() as connection:
        return connection.execute("SELECT value FROM counter WHERE id = 1").fetchone()[0]


def increase_counter():
    # Done in one statement, so no request is lost even with more replicas
    with connect() as connection:
        return connection.execute("UPDATE counter SET value = value + 1 WHERE id = 1 RETURNING value").fetchone()[0]


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        try:
            if self.path == "/pingpong":
                self.send_text(f"pong {increase_counter() - 1}")  # The first pong is 0
            elif self.path == "/pings":
                # Only reports the count, doesn't increase it. Called by "Log output"
                self.send_text(str(read_counter()))
            else:
                self.send_error(404)
        except psycopg.Error as e:
            print(f"Database error: {e}", flush=True)
            self.send_error(503, "Database not available")

    def send_text(self, text):
        body = text.encode()
        self.send_response(200)
        self.send_header("Content-Type", "text/plain")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)


if __name__ == "__main__":
    wait_for_database()
    print(f"Server started on port {port}", flush=True)
    HTTPServer((CONST_HOST, port), Handler).serve_forever()
