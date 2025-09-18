from __future__ import annotations
from typing import Dict, Any, Optional, Tuple
from langraphmultiagent.utils.utils import get_logger
from langraphmultiagent.config.settings import settings

try:
    import boto3
    from botocore.config import Config as BotoConfig
except Exception:  # pragma: no cover - optional at scaffold time
    boto3 = None
    BotoConfig = None  # type: ignore

logger = get_logger(__name__)

class DynamoRepository:
    def __init__(self, region_name: Optional[str] = None):
        region = region_name or settings.aws_region
        if boto3 is None or not region:
            self._client = None  # DynamoDB resource
        else:
            cfg = BotoConfig(region_name=region) if BotoConfig else None
            self._client = boto3.resource("dynamodb", region_name=region, config=cfg)

    def get_item(self, table_name: str, key: Dict[str, Any]) -> Dict[str, Any]:
        logger.info(f"DynamoRepository.get_item table={table_name} key={key}")
        if not self._client:
            return {}
        table = self._client.Table(table_name)
        resp = table.get_item(Key=key)
        return resp.get("Item", {})

    def put_item(self, table_name: str, item: Dict[str, Any]) -> None:
        logger.info(f"DynamoRepository.put_item table={table_name} id={item.get('policy_id')}")
        if not self._client:
            return
        table = self._client.Table(table_name)
        table.put_item(Item=item)

    def get_table_keys(self, table_name: str) -> Tuple[Optional[str], Optional[str]]:
        """Return (hash_key, range_key) names for table if available."""
        if not self._client:
            return None, None
        try:
            meta_client = self._client.meta.client
            desc = meta_client.describe_table(TableName=table_name)
            ks = desc.get("Table", {}).get("KeySchema", [])
            hash_key = None
            range_key = None
            for e in ks:
                if e.get("KeyType") == "HASH":
                    hash_key = e.get("AttributeName")
                elif e.get("KeyType") == "RANGE":
                    range_key = e.get("AttributeName")
            return hash_key, range_key
        except Exception as e:
            logger.warning(f"Could not describe table {table_name}: {e}")
            return None, None
