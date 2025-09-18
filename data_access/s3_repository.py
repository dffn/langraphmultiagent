from __future__ import annotations
from typing import Optional
from langraphmultiagent.utils.utils import get_logger
from langraphmultiagent.config.settings import settings

try:
    import boto3
    from botocore.config import Config as BotoConfig
except Exception:
    boto3 = None
    BotoConfig = None  # type: ignore

logger = get_logger(__name__)

class S3Repository:
    def __init__(self, region_name: Optional[str] = None):
        region = region_name or settings.aws_region
        if boto3 is None or not region:
            self._client = None
        else:
            cfg = BotoConfig(region_name=region) if BotoConfig else None
            self._client = boto3.client("s3", region_name=region, config=cfg)

    def get_object_bytes(self, bucket: str, key: str) -> bytes:
        if not self._client:
            return b""
        resp = self._client.get_object(Bucket=bucket, Key=key)
        return resp["Body"].read()
