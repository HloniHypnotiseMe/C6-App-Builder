from dataclasses import asdict, dataclass, field
from typing import Any

@dataclass
class ReconResult:
    source_type: str
    source: str
    title: str = ""
    description: str = ""
    framework: str = "unknown"
    signals: list[str] = field(default_factory=list)
    build_recommendation: str = ""
    limitations: list[str] = field(default_factory=list)
    def to_dict(self) -> dict[str, Any]:
        return asdict(self)
