from dataclasses import dataclass
from typing import Protocol

import pandas as pd

from .hypothesis import Hypothesis

@dataclass(frozen=True)
class PreparationReport:
    initial_rows: int
    final_rows: int

    selected_columns: tuple[str, ...]
    removed_missing_rows: int

    missing_by_columns: dict[str, int]
    operations: tuple[str, ...]

    @property
    def removed_rows(self) -> int:
        return self.initial_rows - self.final_rows

    @property
    def retention_rate(self) -> float:
        if self.initial_rows == 0:
            return 0.0

        return self.final_rows / self.initial_rows

@dataclass(frozen=True)
class PreparedData:
    data: pd.DataFrame
    report: PreparationReport

class DataPreparer(Protocol):
    def prepare(
            self,
            data: pd.DataFrame,
            hypothesis: Hypothesis
    ) -> PreparedData:
        ...
