from collections.abc import Callable
from dataclasses import dataclass
from typing import Any, Protocol

import pandas as pd


class DataTransformer(Protocol):
    def transform(self, data: pd.DataFrame) -> pd.DataFrame:
        """Transform prepared data before analysis."""
        ...


@dataclass(frozen=True)
class RecodeColumn:
    """Derive a new column by applying a rule to each source value."""

    source: str
    target: str
    recode: Callable[[Any], object]

    def transform(self, data: pd.DataFrame) -> pd.DataFrame:
        if self.target in data.columns:
            raise ValueError(f"Cannot recode into existing column '{self.target}'.")
        return data.assign(**{self.target: data[self.source].map(self.recode)})
