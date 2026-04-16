from __future__ import annotations

from factcheck_mas.config import DebateRulesConfig
from factcheck_mas.models import DebateRound, DebateTranscript, DebateTurn, EvidencePack


def _validate_turn(turn: DebateTurn, evidence_ids: set[str], k: int) -> str | None:
    if not turn.cited_evidence_ids:
        return "missing citations"
    if any(eid not in evidence_ids for eid in turn.cited_evidence_ids):
        return "invalid citation"
    if len(turn.new_queries) > k:
        return "too many new queries"
    return None


def run_debate(
    *,
    claim_id: str,
    evidence_pack: EvidencePack,
    rules: DebateRulesConfig,
) -> DebateTranscript:
    # deterministic placeholder debate for testability
    ids = [item.evidence_id for item in evidence_pack.evidence]
    if not ids:
        return DebateTranscript(claim_id=claim_id, ran=False, rounds=[], debate_delta={"SUPPORTS": 0.0, "REFUTES": 0.0, "NOT_ENOUGH_INFO": 0.05})

    rounds: list[DebateRound] = []
    valid_ids = set(ids)
    for idx in range(rules.max_rounds):
        support_turn = DebateTurn(
            side="SUPPORT",
            round_index=idx,
            points=[f"Support point round {idx}"],
            cited_evidence_ids=[ids[0]],
            new_queries=[] if idx > 0 else [f"query-support-{claim_id}"][: rules.k_new_queries_per_round],
        )
        refute_turn = DebateTurn(
            side="REFUTE",
            round_index=idx,
            points=[f"Refute point round {idx}"],
            cited_evidence_ids=[ids[-1]],
            new_queries=[] if idx > 0 else [f"query-refute-{claim_id}"][: rules.k_new_queries_per_round],
        )

        note = "accepted"
        for turn in (support_turn, refute_turn):
            issue = _validate_turn(turn, valid_ids, rules.k_new_queries_per_round)
            if issue is not None:
                note = f"rejected: {issue}"
        rounds.append(
            DebateRound(
                round_index=idx,
                support_turn=support_turn,
                refute_turn=refute_turn,
                moderator_note=note,
            )
        )

    return DebateTranscript(
        claim_id=claim_id,
        ran=True,
        rounds=rounds,
        debate_delta={"SUPPORTS": 0.0, "REFUTES": 0.0, "NOT_ENOUGH_INFO": 0.0},
    )
