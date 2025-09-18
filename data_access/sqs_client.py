from __future__ import annotations
from typing import List, Optional, Dict, Any, Tuple
from langraphmultiagent.utils.utils import get_logger
from langraphmultiagent.config.settings import settings
from urllib.parse import unquote_plus
import json
import base64

try:
    import boto3
    from botocore.config import Config as BotoConfig
except Exception:
    boto3 = None
    BotoConfig = None  # type: ignore

logger = get_logger(__name__)

class SQSClient:
    def __init__(self, region_name: Optional[str] = None):
        region = region_name or settings.aws_region
        if boto3 is None or not region:
            self._client = None
        else:
            cfg = BotoConfig(region_name=region) if BotoConfig else None
            self._client = boto3.client("sqs", region_name=region, config=cfg)

    def receive_messages(self, queue_url: str, max_messages: int = 1, wait_time: int = 5) -> List[Dict[str, Any]]:
        if not self._client:
            logger.warning("SQS not configured; returning empty list")
            return []
        resp = self._client.receive_message(
            QueueUrl=queue_url,
            MaxNumberOfMessages=max_messages,
            WaitTimeSeconds=wait_time,
        )
        return resp.get("Messages", [])

    def delete_message(self, queue_url: str, receipt_handle: str) -> None:
        if not self._client:
            return
        self._client.delete_message(QueueUrl=queue_url, ReceiptHandle=receipt_handle)

    # ---- Helpers for message decoding ----
    @staticmethod
    def unwrap_body_to_json(body: str) -> Dict[str, Any]:
        try:
            payload = json.loads(body)
        except Exception:
            return {}
        if isinstance(payload.get("Message"), str):
            try:
                payload = json.loads(payload["Message"])  # SNS wrapper
            except Exception:
                pass
        return payload

    @staticmethod
    def extract_s3_location(payload: Dict[str, Any]) -> Optional[Tuple[str, str]]:
        # S3 Event
        recs = payload.get("Records")
        if isinstance(recs, list) and recs:
            s3 = recs[0].get("s3") if isinstance(recs[0], dict) else None
            if isinstance(s3, dict):
                bucket = s3.get("bucket", {}).get("name")
                key = s3.get("object", {}).get("key")
                if bucket and key:
                    return bucket, unquote_plus(key)
        # SES Received with S3 action
        receipt = payload.get("receipt", {}) if isinstance(payload, dict) else {}
        action = receipt.get("action", {}) if isinstance(receipt, dict) else {}
        if action.get("type") == "S3":
            bucket = action.get("bucketName")
            key = action.get("objectKey")
            if bucket and key:
                return bucket, unquote_plus(key)
        return None

    @staticmethod
    def extract_raw_eml_bytes(body: str, payload: Dict[str, Any]) -> Optional[bytes]:
        # Direct body looks like EML
        head = body[:64].lower()
        if head.startswith("from:") or head.startswith("subject:") or "\n\n" in body:
            return body.encode("utf-8", errors="ignore")
        # JSON fields that may carry the EML
        for k in ("eml", "raw", "rawEmail", "content"):
            v = payload.get(k)
            if isinstance(v, str) and ("from:" in v.lower() or "subject:" in v.lower()):
                return v.encode("utf-8", errors="ignore")
        # Base64 variants
        for k in ("eml_base64", "raw_base64", "rawEmailBase64"):
            v = payload.get(k)
            if isinstance(v, str):
                try:
                    return base64.b64decode(v)
                except Exception:
                    continue
        # SES SendEmail Raw format { "RawEmail": { "Data": base64 } }
        raw_email = payload.get("RawEmail")
        if isinstance(raw_email, dict) and isinstance(raw_email.get("Data"), str):
            try:
                return base64.b64decode(raw_email["Data"])
            except Exception:
                pass
        return None
