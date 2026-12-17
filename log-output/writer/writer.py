import os
import time
import uuid
from datetime import datetime, timezone

CONST_DEFAULT_FILE = "/shared/log.txt"

file_path = os.environ.get("FILE", CONST_DEFAULT_FILE)

# Created once on startup
random_string = str(uuid.uuid4())

os.makedirs(os.path.dirname(file_path), exist_ok=True)

while True:
    timestamp = datetime.now(timezone.utc).isoformat(timespec="milliseconds").replace("+00:00", "Z")
    line = f"{timestamp}: {random_string}"

    with open(file_path, "a") as f:
        f.write(line + "\n")

    # Flush is needed. Without this, output may be buffered and you may not see it !
    print(line, flush=True)

    time.sleep(5)
