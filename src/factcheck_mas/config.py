from __future__ import annotations

from pydantic import BaseModel, ConfigDict, Field


class DebateTriggerConfig(BaseModel):
    model_config = ConfigDict(extra="forbid")

    alpha: float = 0.35
    beta: float = 0.10
    delta: float = 0.65
    tau: float = 0.45
    eps: float = 0.10


class DebateRulesConfig(BaseModel):
    model_config = ConfigDict(extra="forbid")

    max_rounds: int = Field(default=2, ge=1, le=3)
    k_new_queries_per_round: int = Field(default=1, ge=0, le=5)


class JudgeConfig(BaseModel):
    model_config = ConfigDict(extra="forbid")

    w_e: float = 0.65
    w_a: float = 0.20
    w_debate: float = 0.15
    min_margin: float = 0.08
    nei_threshold: float = 0.25


class AppConfig(BaseModel):
    model_config = ConfigDict(extra="forbid")

    model_name: str = "gpt-4.1-mini"
    debate_trigger: DebateTriggerConfig = DebateTriggerConfig()
    debate_rules: DebateRulesConfig = DebateRulesConfig()
    judge: JudgeConfig = JudgeConfig()
