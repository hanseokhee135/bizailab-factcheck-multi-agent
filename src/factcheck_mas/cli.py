from __future__ import annotations

import json
from pathlib import Path

import typer
from rich import print

from factcheck_mas.config import AppConfig
from factcheck_mas.eval import evaluate_records, load_jsonl
from factcheck_mas.models import FinalVerdict, json_schema_dict
from factcheck_mas.pipeline import FactCheckPipeline

app = typer.Typer(help="Claim-first, evidence-centered, conflict-triggered fact checking.")


@app.command("run")
def run_cmd(claim: str) -> None:
    pipeline = FactCheckPipeline(config=AppConfig())
    result = pipeline.run(claim)
    print(json.dumps(result.model_dump(mode="json"), indent=2))


@app.command("eval")
def eval_cmd(dataset: Path) -> None:
    records = load_jsonl(dataset)
    pipeline = FactCheckPipeline(config=AppConfig())
    metrics = evaluate_records(records, pipeline)
    print(json.dumps(metrics, indent=2))


@app.command("dump-schema")
def dump_schema(model: str = "FinalVerdict") -> None:
    models = {"FinalVerdict": FinalVerdict}
    if model not in models:
        raise typer.BadParameter(f"unknown model: {model}")
    schema = json_schema_dict(models[model])
    print(json.dumps(schema, indent=2))


if __name__ == "__main__":
    app()
