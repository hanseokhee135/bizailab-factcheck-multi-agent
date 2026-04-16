from __future__ import annotations

import logging
import uuid
from dataclasses import dataclass


@dataclass(frozen=True)
class RunContext:
    trace_id: str
    run_id: str

    @staticmethod
    def create() -> "RunContext":
        return RunContext(trace_id=str(uuid.uuid4()), run_id=str(uuid.uuid4()))


def get_logger(name: str, ctx: RunContext) -> logging.LoggerAdapter[logging.Logger]:
    base = logging.getLogger(name)
    if not base.handlers:
        handler = logging.StreamHandler()
        fmt = "%(asctime)s %(levelname)s [trace_id=%(trace_id)s run_id=%(run_id)s] %(name)s: %(message)s"
        handler.setFormatter(logging.Formatter(fmt))
        base.addHandler(handler)
        base.setLevel(logging.INFO)
    return logging.LoggerAdapter(base, {"trace_id": ctx.trace_id, "run_id": ctx.run_id})
