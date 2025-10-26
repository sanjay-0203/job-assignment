from pydantic import BaseModel
from typing import List, Optional
from datetime import datetime

class Signatory(BaseModel):
    name: str
    title: str

class LiabilityCap(BaseModel):
    amount: float
    currency: str

class ContractFields(BaseModel):
    parties: List[str]
    effective_date: Optional[datetime]
    term: Optional[str]
    governing_law: Optional[str]
    payment_terms: Optional[str]
    termination: Optional[str]
    auto_renewal: Optional[bool]
    confidentiality: Optional[str]
    indemnity: Optional[str]
    liability_cap: Optional[LiabilityCap]
    signatories: List[Signatory]

class Query(BaseModel):
    question: str
    document_ids: List[str]

class Citation(BaseModel):
    document_id: str
    page: int
    char_start: int
    char_end: int
    text: str

class Answer(BaseModel):
    answer: str
    citations: List[Citation]

from enum import Enum

class RiskSeverity(str, Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"

class RiskFinding(BaseModel):
    severity: RiskSeverity
    description: str
    clause_type: str
    evidence: Citation

class WebhookRegistration(BaseModel):
    url: str
    events: List[str]
    secret: str  # For webhook signature verification

class Document(BaseModel):
    id: str
    filename: str
    content: str
    metadata: dict
    created_at: datetime
    updated_at: datetime