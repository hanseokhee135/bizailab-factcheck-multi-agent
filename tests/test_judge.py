from datetime import UTC, datetime

from factcheck_mas.agents.judge import finalize_atomic
from factcheck_mas.config import JudgeConfig
from factcheck_mas.models import ClaimAssessment, DebateTranscript, EvidenceItem, Label, SourceType, Span, VerifierOutput


def test_judge_returns_nei_when_margin_low() -> None:
    e = EvidenceItem(
        evidence_id="e1",
        source_type=SourceType.WEB,
        uri="u",
        doc_id="d",
        span=Span(start=0, end=1),
        quote="neutral",
        retrieved_at=datetime.now(UTC),
        published_at=None,
        retrieval_score=0.5,
        credibility=0.5,
        credibility_reason="ok",
        hash="h",
        license=None,
        notes="n",
    )
    va = VerifierOutput(verifier_id="A", assessments=[ClaimAssessment(claim_id="c1", label=Label.SUPPORTS, confidence=0.51, reasoning="", cited_evidence_ids=["e1"], support_score=0.5, refute_score=0.4)], retrieved_new_queries=[])
    vb = VerifierOutput(verifier_id="B", assessments=[ClaimAssessment(claim_id="c1", label=Label.REFUTES, confidence=0.51, reasoning="", cited_evidence_ids=["e1"], support_score=0.4, refute_score=0.5)], retrieved_new_queries=[])
    debate = DebateTranscript(claim_id="c1", ran=False, rounds=[], debate_delta={"SUPPORTS": 0.0, "REFUTES": 0.0, "NOT_ENOUGH_INFO": 0.0})
    v = finalize_atomic(claim_id="c1", evidence=[e], verifiers=[va, vb], debate=debate, config=JudgeConfig())
    assert v.label == Label.NOT_ENOUGH_INFO
