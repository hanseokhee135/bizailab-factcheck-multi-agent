from __future__ import annotations

from datetime import UTC, datetime

from factcheck_mas.models import (
    AtomicClaim,
    ClaimAssessment,
    ClaimSet,
    EvidenceItem,
    EvidencePack,
    Label,
    SourceType,
    Span,
    VerifierOutput,
)


def refine_claim(claim: str) -> ClaimSet:
    return ClaimSet(original_claim=claim, atomic_claims=[AtomicClaim(claim_id="c1", text=claim.strip())])


def retrieve_evidence(claim_id: str, text: str) -> EvidencePack:
    now = datetime.now(UTC)
    item = EvidenceItem(
        evidence_id=f"{claim_id}-e1",
        source_type=SourceType.WEB,
        uri="https://example.com/evidence",
        doc_id="doc-1",
        span=Span(start=0, end=min(120, len(text))),
        quote=f"This quote may support or refute: {text}",
        retrieved_at=now,
        published_at=None,
        retrieval_score=0.8,
        credibility=0.6,
        credibility_reason="Example source for scaffold",
        hash="sha256:example",
        license=None,
        notes="placeholder",
    )
    return EvidencePack(claim_id=claim_id, query_log=[f"search:{text}"], evidence=[item])


def verify(verifier_id: str, claim_id: str, evidence_pack: EvidencePack) -> VerifierOutput:
    confidence = 0.7 if verifier_id == "A" else 0.68
    label = Label.SUPPORTS if verifier_id == "A" else Label.REFUTES
    assessment = ClaimAssessment(
        claim_id=claim_id,
        label=label,
        confidence=confidence,
        reasoning="Structured verifier output",
        cited_evidence_ids=[evidence_pack.evidence[0].evidence_id] if evidence_pack.evidence else [],
        support_score=0.6 if verifier_id == "A" else 0.4,
        refute_score=0.4 if verifier_id == "A" else 0.6,
    )
    return VerifierOutput(
        verifier_id="A" if verifier_id == "A" else "B",
        assessments=[assessment],
        retrieved_new_queries=[],
    )
