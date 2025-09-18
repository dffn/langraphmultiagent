import logging
import json
from typing import Any

_DEF_FORMAT = "%(asctime)s %(levelname)s [%(name)s] %(message)s"

_logging_configured = False

def _configure_root_logger() -> None:
    global _logging_configured
    if _logging_configured:
        return
    logging.basicConfig(level=logging.INFO, format=_DEF_FORMAT)
    _logging_configured = True

def get_logger(name: str) -> logging.Logger:
    _configure_root_logger()
    return logging.getLogger(name)


def to_json(data: Any) -> str:
    try:
        return json.dumps(data, default=str, ensure_ascii=False, indent=2)
    except Exception:
        return str(data)
