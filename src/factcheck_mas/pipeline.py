from __future__ import annotations

from dataclasses import dataclass

from factcheck_mas.agents.conflict import analyze_conflict
from factcheck_mas.agents.core import refine_claim, retrieve_evidence, verify
from factcheck_mas.agents.debate import run_debate
from factcheck_mas.agents.judge import finalize_atomic
from factcheck_mas.config import AppConfig
from factcheck_mas.logging_utils import RunContext, get_logger
from factcheck_mas.models import AuditTrail, FinalVerdict, Label


@dataclass
class FactCheckPipeline:
    config: AppConfig

    def run(self, claim: str) -> FinalVerdict:
        ctx = RunContext.create()
        logger = get_logger(__name__, ctx)
        logger.info("starting run")

        claim_set = refine_claim(claim)

        per_atomic = []
        all_evidence = []
        queries: dict[str, list[str]] = {}
        decisions = []
        transcripts = []

        for atomic in claim_set.atomic_claims:
            pack = retrieve_evidence(atomic.claim_id, atomic.text)
            queries[atomic.claim_id] = list(pack.query_log)
            all_evidence.extend(pack.evidence)

            va = verify("A", atomic.claim_id, pack)
            vb = verify("B", atomic.claim_id, pack)
            decision = analyze_conflict(
                claim_id=atomic.claim_id,
                assessment_a=va.assessments[0],
                assessment_b=vb.assessments[0],
                config=self.config.debate_trigger,
            )
            decisions.append(decision)

            debate = run_debate(claim_id=atomic.claim_id, evidence_pack=pack, rules=self.config.debate_rules) if decision.triggered else None
            if debate is not None:
                transcripts.append(debate)

            verdict = finalize_atomic(
                claim_id=atomic.claim_id,
                evidence=pack.evidence,
                verifiers=[va, vb],
                debate=debate,
                config=self.config.judge,
            )
            per_atomic.append(verdict)

        final_label = Label.NOT_ENOUGH_INFO
        if any(v.label == Label.REFUTES for v in per_atomic):
            final_label = Label.REFUTES
        elif all(v.label == Label.SUPPORTS for v in per_atomic):
            final_label = Label.SUPPORTS

        confidence = sum(v.confidence for v in per_atomic) / max(1, len(per_atomic))

        return FinalVerdict(
            final_label=final_label,
            confidence=confidence,
            per_atomic_claim=per_atomic,
            evidence=all_evidence,
            audit_trail=AuditTrail(
                trace_id=ctx.trace_id,
                run_id=ctx.run_id,
                queries=queries,
                trigger_decisions=decisions,
                debate_transcripts=transcripts,
            ),
        )
