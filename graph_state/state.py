from __future__ import annotations
from typing import Optional, Dict, Any, List
from pydantic import BaseModel, Field

class EmailData(BaseModel):
    subject: Optional[str] = None
    body: Optional[str] = None
    sender: Optional[str] = None
    recipients: Optional[List[str]] = None
    attachments: Optional[List[str]] = None

class ExtractedDocumentData(BaseModel):
    raw_text: Optional[str] = None
    entities: Dict[str, Any] = Field(default_factory=dict)

class PolicyData(BaseModel):
    policy_id: Optional[str] = None
    policy_content: Optional[Dict[str, Any]] = None

class ValidationResult(BaseModel):
    is_valid: Optional[bool] = None
    issues: List[str] = Field(default_factory=list)

class UpdateResult(BaseModel):
    updated: Optional[bool] = None
    details: Optional[str] = None

class GraphMetadata(BaseModel):
    run_id: Optional[str] = None
    step: Optional[str] = None

class GraphState(BaseModel):
    email: EmailData = Field(default_factory=EmailData)
    extracted: ExtractedDocumentData = Field(default_factory=ExtractedDocumentData)
    policy: PolicyData = Field(default_factory=PolicyData)
    validation: ValidationResult = Field(default_factory=ValidationResult)
    update: UpdateResult = Field(default_factory=UpdateResult)
    meta: GraphMetadata = Field(default_factory=GraphMetadata)

    def merge(self, other: "GraphState") -> "GraphState":
        data = self.model_dump()
        other_data = other.model_dump(exclude_none=True)
        for key, value in other_data.items():
            if isinstance(value, dict) and isinstance(data.get(key), dict):
                data[key].update(value)
            else:
                data[key] = value
        return GraphState(**data)
