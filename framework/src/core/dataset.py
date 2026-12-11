from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class Dataset:
    """Describe a dataset and its local and remote sources."""

    name: str
    description: str
    url: str | None = None
    local_path: Path | None = None
