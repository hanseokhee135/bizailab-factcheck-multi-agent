from __future__ import annotations

import math
from collections import defaultdict

from factcheck_mas.config import JudgeConfig
from factcheck_mas.models import (
    AtomicVerdict,
    DebateTranscript,
    EvidenceItem,
    Label,
    VerifierOutput,
)


def _stance(evidence: EvidenceItem, label: Label) -> float:
    q = evidence.quote.lower()
    if label == Label.SUPPORTS:
        return 1.0 if "support" in q or "confirm" in q else 0.0
    if label == Label.REFUTES:
        return 1.0 if "refute" in q or "contradict" in q else 0.0
    return 0.2


def score_labels(
    *,
    evidence: list[EvidenceItem],
    verifiers: list[VerifierOutput],
    debate: DebateTranscript | None,
    config: JudgeConfig,
) -> dict[Label, float]:
    scores: dict[Label, float] = defaultdict(float)
    for label in Label:
        scores[label] += sum(config.w_e * item.credibility * _stance(item, label) for item in evidence)
        for output in verifiers:
            for ass in output.assessments:
                p = 1e-6
                if ass.label == label:
                    p = max(ass.confidence, p)
                elif label == Label.NOT_ENOUGH_INFO:
                    p = max(1.0 - ass.confidence, p)
                scores[label] += config.w_a * math.log(p)

        if debate is not None:
            scores[label] += config.w_debate * debate.debate_delta.get(label.value, 0.0)

    return dict(scores)


def finalize_atomic(
    *,
    claim_id: str,
    evidence: list[EvidenceItem],
    verifiers: list[VerifierOutput],
    debate: DebateTranscript | None,
    config: JudgeConfig,
) -> AtomicVerdict:
    scores = score_labels(evidence=evidence, verifiers=verifiers, debate=debate, config=config)
    ranked = sorted(scores.items(), key=lambda x: x[1], reverse=True)
    top_label, top_score = ranked[0]
    second_score = ranked[1][1]
    margin = top_score - second_score

    if margin < config.min_margin or top_score < config.nei_threshold:
        chosen = Label.NOT_ENOUGH_INFO
    else:
        chosen = top_label

    confidence = max(0.0, min(1.0, 0.5 + margin))
    return AtomicVerdict(
        claim_id=claim_id,
        label=chosen,
        confidence=confidence,
        evidence_ids=[item.evidence_id for item in evidence],
    )
