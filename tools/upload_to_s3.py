from __future__ import annotations
import pathlib
from typing import Optional

import boto3
from botocore.exceptions import ClientError

from langraphmultiagent.utils.utils import get_logger
from langraphmultiagent.config.settings import settings

logger = get_logger(__name__)


def upload_file(path: str, bucket: str, key: Optional[str] = None) -> None:
    p = pathlib.Path(path)
    if not p.exists():
        raise FileNotFoundError(path)
    if key is None:
        key = p.name

    s3 = boto3.client("s3", region_name=settings.aws_region)
    try:
        s3.upload_file(str(p), bucket, key)
        logger.info(f"Uploaded {p} to s3://{bucket}/{key}")
    except ClientError as e:
        logger.error(f"S3 upload failed: {e}")
        raise


if __name__ == "__main__":
    import sys
    if len(sys.argv) < 3:
        print("Usage: python -m langraphmultiagent.tools.upload_to_s3 <bucket> <path> [key]")
        sys.exit(1)
    bucket = sys.argv[1]
    path = sys.argv[2]
    key = sys.argv[3] if len(sys.argv) > 3 else None
    upload_file(path, bucket, key)
