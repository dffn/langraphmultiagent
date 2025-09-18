from __future__ import annotations
from typing import Tuple, List, Optional
from email import policy
from email.parser import BytesParser
from pathlib import Path


def parse_eml(path: str | Path) -> Tuple[str, str, Optional[str], List[str]]:
    """Parse an .eml file and return (subject, body, sender, recipients).

    Note: This is a simple parser for text/plain bodies.
    """
    p = Path(path)
    with p.open("rb") as f:
        msg = BytesParser(policy=policy.default).parse(f)

    return _extract(msg)


def parse_eml_bytes(data: bytes) -> Tuple[str, str, Optional[str], List[str]]:
    msg = BytesParser(policy=policy.default).parsebytes(data)
    return _extract(msg)


def _extract(msg) -> Tuple[str, str, Optional[str], List[str]]:
    subject = msg.get("Subject", "")
    sender = msg.get("From")
    rcpts: List[str] = []
    for header in ("To", "Cc", "Bcc"):
        v = msg.get_all(header, [])
        if v:
            for item in v:
                rcpts.extend([addr.strip() for addr in str(item).split(",") if addr.strip()])

    body = ""
    if msg.is_multipart():
        for part in msg.walk():
            if part.get_content_type() == "text/plain":
                body += part.get_content()
    else:
        body = msg.get_content() or ""

    return subject, body, sender, rcpts
