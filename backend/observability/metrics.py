from dataclasses import dataclass, field
from datetime import datetime
from typing import Dict, List, Optional
import structlog

logger = structlog.get_logger("prinabox.metrics")

# Pricing per million tokens (Gemini 2.5 Flash / Flash Lite estimates)
COST_PER_MILLION_INPUT = 0.075
COST_PER_MILLION_OUTPUT = 0.30


@dataclass
class AgentTurnMetric:
    agent_name: str
    prompt_tokens: int
    completion_tokens: int
    total_tokens: int
    duration_seconds: float
    timestamp: datetime = field(default_factory=datetime.utcnow)

    @property
    def estimated_cost_usd(self) -> float:
        input_cost = (self.prompt_tokens / 1_000_000) * COST_PER_MILLION_INPUT
        output_cost = (self.completion_tokens / 1_000_000) * COST_PER_MILLION_OUTPUT
        return input_cost + output_cost


class RunMetricsCollector:
    """Aggregates latency, token consumption, and cost estimates across multi-agent cycles."""

    def __init__(self, run_id: str):
        self.run_id = run_id
        self.turns: List[AgentTurnMetric] = []

    def record_turn(
        self,
        agent_name: str,
        prompt_tokens: int,
        completion_tokens: int,
        duration_seconds: float,
    ) -> AgentTurnMetric:
        metric = AgentTurnMetric(
            agent_name=agent_name,
            prompt_tokens=prompt_tokens,
            completion_tokens=completion_tokens,
            total_tokens=prompt_tokens + completion_tokens,
            duration_seconds=duration_seconds,
        )
        self.turns.append(metric)
        logger.info(
            "Agent turn recorded",
            run_id=self.run_id,
            agent=agent_name,
            tokens=metric.total_tokens,
            duration=f"{duration_seconds:.2f}s",
            cost_usd=f"${metric.estimated_cost_usd:.6f}",
        )
        return metric

    def get_summary(self) -> Dict[str, float | int]:
        total_prompt = sum(t.prompt_tokens for t in self.turns)
        total_completion = sum(t.completion_tokens for t in self.turns)
        total_duration = sum(t.duration_seconds for t in self.turns)
        total_cost = sum(t.estimated_cost_usd for t in self.turns)

        return {
            "total_turns": len(self.turns),
            "total_prompt_tokens": total_prompt,
            "total_completion_tokens": total_completion,
            "total_tokens": total_prompt + total_completion,
            "total_duration_seconds": round(total_duration, 2),
            "total_estimated_cost_usd": round(total_cost, 6),
        }