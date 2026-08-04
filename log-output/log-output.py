import time
import uuid
from datetime import datetime, timezone

random_string = str(uuid.uuid4())

while (True):
    datetime_string = str(datetime.now(timezone.utc))

    # Flush is needed. Without this, output may be buffered and you may not see it !
    print(datetime_string, ':', random_string, flush=True)

    time.sleep(5)
