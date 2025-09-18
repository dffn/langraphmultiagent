from __future__ import annotations
from typing import Optional
from pydantic import BaseModel
from langraphmultiagent.graph_state.state import GraphState, ExtractedDocumentData
from langraphmultiagent.utils.utils import get_logger

logger = get_logger(__name__)

class DocumentIntelligenceConfig(BaseModel):
    use_textract: bool = True

class DocumentIntelligenceAgent:
    def __init__(self, config: Optional[DocumentIntelligenceConfig] = None):
        self.config = config or DocumentIntelligenceConfig()

    def run(self, state: GraphState) -> GraphState:
        logger.info("DocumentIntelligenceAgent running")
        # TODO: integrate with AWS Textract and Bedrock LLM for entity extraction
        raw_text = state.extracted.raw_text or ""
        entities = state.extracted.entities or {}
        return GraphState(extracted=ExtractedDocumentData(raw_text=raw_text, entities=entities))
