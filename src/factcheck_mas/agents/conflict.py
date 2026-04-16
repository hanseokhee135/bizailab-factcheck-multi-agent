from __future__ import annotations

from dataclasses import dataclass

from factcheck_mas.config import DebateTriggerConfig
from factcheck_mas.models import ClaimAssessment, ConflictDecision


@dataclass(frozen=True)
class ConflictMetrics:
    overlap: float
    label_conflict: bool
    internal_conflict: bool


def evidence_overlap(a_ids: set[str], b_ids: set[str]) -> float:
    union = a_ids | b_ids
    if not union:
        return 0.0
    return len(a_ids & b_ids) / len(union)


def analyze_conflict(
    *,
    claim_id: str,
    assessment_a: ClaimAssessment,
    assessment_b: ClaimAssessment,
    config: DebateTriggerConfig,
) -> ConflictDecision:
    overlap = evidence_overlap(set(assessment_a.cited_evidence_ids), set(assessment_b.cited_evidence_ids))
    label_conflict = (
        assessment_a.label != assessment_b.label
        and min(assessment_a.confidence, assessment_b.confidence) >= config.delta
    )
    internal_conflict = (
        assessment_a.support_score >= config.tau
        and assessment_a.refute_score >= config.tau
        and abs(assessment_a.support_score - assessment_a.refute_score) <= config.eps
    ) or (
        assessment_b.support_score >= config.tau
        and assessment_b.refute_score >= config.tau
        and abs(assessment_b.support_score - assessment_b.refute_score) <= config.eps
    )

    if overlap >= config.alpha and label_conflict:
        return ConflictDecision(
            claim_id=claim_id,
            overlap=overlap,
            label_conflict=label_conflict,
            triggered=True,
            trigger_reason="T1",
        )
    if overlap <= config.beta and label_conflict:
        return ConflictDecision(
            claim_id=claim_id,
            overlap=overlap,
            label_conflict=label_conflict,
            triggered=True,
            trigger_reason="T2",
        )
    if internal_conflict:
        return ConflictDecision(
            claim_id=claim_id,
            overlap=overlap,
            label_conflict=label_conflict,
            triggered=True,
            trigger_reason="T3",
        )

    return ConflictDecision(
        claim_id=claim_id,
        overlap=overlap,
        label_conflict=label_conflict,
        triggered=False,
        trigger_reason="NONE",
    )
