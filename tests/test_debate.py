from datetime import UTC, datetime

from factcheck_mas.agents.debate import run_debate
from factcheck_mas.config import DebateRulesConfig
from factcheck_mas.models import EvidenceItem, EvidencePack, SourceType, Span


def test_debate_rules_enforced() -> None:
    e = EvidenceItem(
        evidence_id="e1",
        source_type=SourceType.WEB,
        uri="u",
        doc_id="d",
        span=Span(start=0, end=1),
        quote="support",
        retrieved_at=datetime.now(UTC),
        published_at=None,
        retrieval_score=0.9,
        credibility=0.8,
        credibility_reason="ok",
        hash="h",
        license=None,
        notes="n",
    )
    t = run_debate(
        claim_id="c1",
        evidence_pack=EvidencePack(claim_id="c1", query_log=[], evidence=[e]),
        rules=DebateRulesConfig(max_rounds=2, k_new_queries_per_round=1),
    )
    assert t.ran
    assert len(t.rounds) == 2
    assert all(r.moderator_note == "accepted" for r in t.rounds)
