import json
import uuid
from typing import Any

class StructLogger:
    def log(self, level: str, message: str, **kwargs: Any) -> None:
        record = {
            "request_id": kwargs.pop("request_id", None),
            "level": level,
            "message": message,
            **kwargs,
        }
        print(json.dumps(record))

get_logger = StructLogger()
