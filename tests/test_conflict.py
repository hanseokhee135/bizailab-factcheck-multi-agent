from factcheck_mas.agents.conflict import analyze_conflict
from factcheck_mas.config import DebateTriggerConfig
from factcheck_mas.models import ClaimAssessment, Label


def mk(label: Label, conf: float, ids: list[str], support: float, refute: float) -> ClaimAssessment:
    return ClaimAssessment(
        claim_id="c1",
        label=label,
        confidence=conf,
        reasoning="x",
        cited_evidence_ids=ids,
        support_score=support,
        refute_score=refute,
    )


def test_trigger_t1_overlap_high_and_label_conflict() -> None:
    c = DebateTriggerConfig()
    d = analyze_conflict(
        claim_id="c1",
        assessment_a=mk(Label.SUPPORTS, 0.8, ["e1", "e2"], 0.7, 0.2),
        assessment_b=mk(Label.REFUTES, 0.8, ["e1", "e2", "e3"], 0.2, 0.8),
        config=c,
    )
    assert d.triggered and d.trigger_reason == "T1"


def test_trigger_t3_internal_conflict() -> None:
    c = DebateTriggerConfig()
    d = analyze_conflict(
        claim_id="c1",
        assessment_a=mk(Label.SUPPORTS, 0.5, ["e1"], 0.48, 0.46),
        assessment_b=mk(Label.SUPPORTS, 0.5, ["e2"], 0.4, 0.3),
        config=c,
    )
    assert d.triggered and d.trigger_reason == "T3"
