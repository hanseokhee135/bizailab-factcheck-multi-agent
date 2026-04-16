from __future__ import annotations

from datetime import datetime
from enum import Enum
from typing import Any, Literal

from pydantic import BaseModel, ConfigDict, Field


class StrictBaseModel(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=False)


class Label(str, Enum):
    SUPPORTS = "SUPPORTS"
    REFUTES = "REFUTES"
    NOT_ENOUGH_INFO = "NOT_ENOUGH_INFO"


class SourceType(str, Enum):
    WEB = "WEB"
    PAPER = "PAPER"
    DATABASE = "DATABASE"
    NEWS = "NEWS"
    OTHER = "OTHER"


class Span(StrictBaseModel):
    start: int
    end: int


class AtomicClaim(StrictBaseModel):
    claim_id: str
    text: str


class ClaimSet(StrictBaseModel):
    original_claim: str
    atomic_claims: list[AtomicClaim]


class EvidenceItem(StrictBaseModel):
    evidence_id: str
    source_type: SourceType
    uri: str
    doc_id: str
    span: Span
    quote: str
    retrieved_at: datetime
    published_at: datetime | None
    retrieval_score: float = Field(ge=0.0, le=1.0)
    credibility: float = Field(ge=0.0, le=1.0)
    credibility_reason: str
    hash: str
    license: str | None
    notes: str


class EvidencePack(StrictBaseModel):
    claim_id: str
    query_log: list[str]
    evidence: list[EvidenceItem]


class ClaimAssessment(StrictBaseModel):
    claim_id: str
    label: Label
    confidence: float = Field(ge=0.0, le=1.0)
    reasoning: str
    cited_evidence_ids: list[str]
    support_score: float = Field(ge=0.0, le=1.0)
    refute_score: float = Field(ge=0.0, le=1.0)


class VerifierOutput(StrictBaseModel):
    verifier_id: Literal["A", "B"]
    assessments: list[ClaimAssessment]
    retrieved_new_queries: list[str]


class ConflictDecision(StrictBaseModel):
    claim_id: str
    overlap: float = Field(ge=0.0, le=1.0)
    label_conflict: bool
    triggered: bool
    trigger_reason: Literal["T1", "T2", "T3", "NONE"]


class DebateTurn(StrictBaseModel):
    side: Literal["SUPPORT", "REFUTE"]
    round_index: int
    points: list[str]
    cited_evidence_ids: list[str]
    new_queries: list[str]


class DebateRound(StrictBaseModel):
    round_index: int
    support_turn: DebateTurn
    refute_turn: DebateTurn
    moderator_note: str


class DebateTranscript(StrictBaseModel):
    claim_id: str
    ran: bool
    rounds: list[DebateRound]
    debate_delta: dict[str, float]


class AtomicVerdict(StrictBaseModel):
    claim_id: str
    label: Label
    confidence: float = Field(ge=0.0, le=1.0)
    evidence_ids: list[str]


class AuditTrail(StrictBaseModel):
    trace_id: str
    run_id: str
    queries: dict[str, list[str]]
    trigger_decisions: list[ConflictDecision]
    debate_transcripts: list[DebateTranscript]


class FinalVerdict(StrictBaseModel):
    final_label: Label
    confidence: float = Field(ge=0.0, le=1.0)
    per_atomic_claim: list[AtomicVerdict]
    evidence: list[EvidenceItem]
    audit_trail: AuditTrail


def json_schema_dict(model: type[BaseModel]) -> dict[str, Any]:
    schema = model.model_json_schema()

    def _walk(node: Any) -> None:
        if isinstance(node, dict):
            if node.get("type") == "object" and "properties" in node:
                props = node["properties"]
                node["required"] = list(props.keys())
                node["additionalProperties"] = False
            for value in node.values():
                _walk(value)
        elif isinstance(node, list):
            for item in node:
                _walk(item)

    _walk(schema)
    return schema
