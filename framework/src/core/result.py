from dataclasses import dataclass

@dataclass(frozen=True)
class HypothesisResult:
    hypothesis_id: str
    sample_size: int
