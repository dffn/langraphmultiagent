from __future__ import annotations
from typing import Optional, Dict, Any
from pydantic import BaseModel
from datetime import datetime, timezone
import re

from langraphmultiagent.graph_state.state import GraphState
from langraphmultiagent.utils.utils import get_logger
from langraphmultiagent.data_access.dynamodb_repository import DynamoRepository
from langraphmultiagent.config.settings import settings

logger = get_logger(__name__)

class DataSynapseConfig(BaseModel):
    table_name: str = settings.dynamodb_table or "policies"

class DataSynapseAgent:
    def __init__(self, repo: Optional[DynamoRepository] = None, config: Optional[DataSynapseConfig] = None):
        self.repo = repo or DynamoRepository(region_name=settings.aws_region)
        self.config = config or DataSynapseConfig()

    def _derive_policy_id(self, state: GraphState) -> Optional[str]:
        pid = state.policy.policy_id
        if pid:
            return pid
        body = state.email.body or ""
        m = re.search(r"Policy\s*ID:\s*([A-Za-z0-9_-]+)", body, flags=re.IGNORECASE)
        return m.group(1) if m else None

    def get_policy(self, policy_id: str) -> Dict[str, Any]:
        return self.repo.get_item(self.config.table_name, {"policy_id": policy_id})

    def save_policy(self, item: Dict[str, Any]) -> None:
        self.repo.put_item(self.config.table_name, item)

    def run(self, state: GraphState) -> GraphState:
        logger.info("DataSynapseAgent running (persisting to DynamoDB)")
        policy_id = self._derive_policy_id(state) or f"RUN-{state.meta.run_id or datetime.now(timezone.utc).strftime('%Y%m%d%H%M%S')}"

        # Determine correct partition key name
        hash_key, _ = self.repo.get_table_keys(self.config.table_name)
        pk_attr = hash_key or "policy_id"

        item: Dict[str, Any] = {
            pk_attr: policy_id,
            "policy_id": policy_id,  # keep a copy for convenience
            "email_subject": state.email.subject,
            "email_sender": state.email.sender,
            "email_recipients": state.email.recipients or [],
            "email_body": state.email.body,
            "extracted_entities": state.extracted.entities,
            "validation_is_valid": state.validation.is_valid,
            "validation_issues": state.validation.issues,
            "service_updated": state.update.updated,
            "service_details": state.update.details,
            "meta_run_id": state.meta.run_id,
            "ts_iso": datetime.now(timezone.utc).isoformat(),
        }
        try:
            self.save_policy(item)
            logger.info(f"Saved item to {self.config.table_name}: {pk_attr}={policy_id}")
        except Exception as e:
            logger.warning(f"Failed to save to DynamoDB: {e}")
        return state
