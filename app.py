from __future__ import annotations
import sys
import pathlib

# Enable running this file directly: `python app.py`
if __package__ is None:
    pkg_parent = str(pathlib.Path(__file__).resolve().parents[1])
    if pkg_parent not in sys.path:
        sys.path.append(pkg_parent)

from typing import Dict, Any, Optional, Tuple
import argparse
import json

from langraphmultiagent.workflow import build_workflow
from langraphmultiagent.utils.utils import get_logger, to_json
from langraphmultiagent.utils.email_loader import parse_eml, parse_eml_bytes
from langraphmultiagent.data_access.sqs_client import SQSClient
from langraphmultiagent.data_access.s3_repository import S3Repository

logger = get_logger(__name__)


def main(argv: Optional[list[str]] = None):
    parser = argparse.ArgumentParser(description="Run multi-agent workflow")
    parser.add_argument("--eml", type=str, default=None, help="Path to .eml file to process")
    parser.add_argument("--sqs-url", type=str, default=None, help="SQS queue URL to poll one message from")
    args = parser.parse_args(argv)

    if args.sqs_url:
        initial = _process_one_sqs(args.sqs_url)
    elif args.eml:
        subject, body, sender, rcpts = parse_eml(args.eml)
        initial = {
            "email": {"subject": subject, "body": body, "sender": sender, "recipients": rcpts},
            "extracted": {},
            "policy": {},
            "validation": {},
            "update": {},
            "meta": {"run_id": "demo-eml"},
        }
    else:
        initial = {
            "email": {"subject": "Hello", "body": "Please update my policy."},
            "extracted": {},
            "policy": {"policy_id": "POL123"},
            "validation": {},
            "update": {},
            "meta": {"run_id": "demo"},
        }

    flow = build_workflow()

    if callable(flow):
        result = flow(initial)
    else:
        result = flow.invoke(initial)

    logger.info("Result:\n" + to_json(result))


def _process_one_sqs(queue_url: str) -> Dict[str, Any]:
    sqs = SQSClient()
    s3 = S3Repository()

    msgs = sqs.receive_messages(queue_url, max_messages=1, wait_time=5)
    if not msgs:
        raise SystemExit("No SQS messages available.")
    msg = msgs[0]

    body = msg.get("Body") or "{}"
    payload = SQSClient.unwrap_body_to_json(body)

    # 1) If raw EML is in the body/payload, process directly
    raw = SQSClient.extract_raw_eml_bytes(body, payload)
    if raw:
        subject, body_text, sender, rcpts = parse_eml_bytes(raw)
    else:
        # 2) Else find S3/SES location
        loc = SQSClient.extract_s3_location(payload)
        if not loc:
            logger.error("SQS message not recognized as EML/S3/SES event. Body=\n" + body)
            raise SystemExit("SQS message missing EML or S3 location")
        bucket, key = loc
        data = s3.get_object_bytes(bucket, key)
        subject, body_text, sender, rcpts = parse_eml_bytes(data)

    # delete only after parse succeeds
    if "ReceiptHandle" in msg:
        sqs.delete_message(queue_url, msg["ReceiptHandle"])

    return {
        "email": {"subject": subject, "body": body_text, "sender": sender, "recipients": rcpts},
        "extracted": {},
        "policy": {},
        "validation": {},
        "update": {},
        "meta": {"run_id": "sqs"},
    }


if __name__ == "__main__":
    main()
