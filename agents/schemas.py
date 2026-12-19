from __future__ import annotations

from dataclasses import asdict, dataclass, field
from typing import Any


@dataclass
class AgentOutput:
    agent: str
    summary: str
    findings: list[str] = field(default_factory=list)
    recommendations: list[str] = field(default_factory=list)
    evidence: list[dict[str, str]] = field(default_factory=list)
    missing_information: list[str] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


def user_evidence(field_name: str, value: Any) -> dict[str, str]:
    return {
        "claim": f"{field_name} was supplied as {value!r}.",
        "source": "user-provided input",
        "verification": "Not independently verified.",
    }
