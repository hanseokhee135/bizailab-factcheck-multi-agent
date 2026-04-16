from __future__ import annotations

import json
from pathlib import Path
from typing import Iterable

from factcheck_mas.models import Label
from factcheck_mas.pipeline import FactCheckPipeline


class EvalRecord(dict[str, str]):
    claim: str
    label: str


def load_jsonl(path: Path) -> list[EvalRecord]:
    rows: list[EvalRecord] = []
    with path.open("r", encoding="utf-8") as f:
        for line in f:
            rows.append(json.loads(line))
    return rows


def _macro_f1(labels: list[str], preds: list[str]) -> float:
    classes = sorted(set(labels) | set(preds))
    f1s: list[float] = []
    for cls in classes:
        tp = sum(1 for y, p in zip(labels, preds, strict=True) if y == cls and p == cls)
        fp = sum(1 for y, p in zip(labels, preds, strict=True) if y != cls and p == cls)
        fn = sum(1 for y, p in zip(labels, preds, strict=True) if y == cls and p != cls)
        prec = tp / (tp + fp) if tp + fp else 0.0
        rec = tp / (tp + fn) if tp + fn else 0.0
        f1s.append((2 * prec * rec / (prec + rec)) if prec + rec else 0.0)
    return sum(f1s) / len(f1s) if f1s else 0.0


def evaluate_records(records: Iterable[EvalRecord], pipeline: FactCheckPipeline) -> dict[str, float]:
    labels: list[str] = []
    preds: list[str] = []
    trigger_count = 0
    total = 0

    for row in records:
        verdict = pipeline.run(row["claim"])
        labels.append(row["label"])
        preds.append(verdict.final_label.value)
        trigger_count += sum(1 for d in verdict.audit_trail.trigger_decisions if d.triggered)
        total += 1

    accuracy = sum(1 for y, p in zip(labels, preds, strict=True) if y == p) / max(1, len(labels))
    macro_f1 = _macro_f1(labels, preds)
    return {
        "count": float(total),
        "accuracy": accuracy,
        "macro_f1": macro_f1,
        "debate_trigger_rate": trigger_count / max(1, total),
    }


def dataset_label_mapping(name: str, raw_label: str) -> Label:
    lowered = raw_label.lower()
    if name.lower() == "hover":
        return Label.SUPPORTS if lowered in {"supported", "support"} else Label.NOT_ENOUGH_INFO
    if lowered in {"supports", "entails", "supported"}:
        return Label.SUPPORTS
    if lowered in {"refutes", "contradicts", "refuted"}:
        return Label.REFUTES
    return Label.NOT_ENOUGH_INFO
