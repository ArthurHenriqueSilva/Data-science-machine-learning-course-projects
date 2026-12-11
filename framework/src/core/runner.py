from dataclasses import dataclass
from typing import Protocol, Sequence

import pandas as pd

from .data_preparer import (
    DataPreparer,
    PreparedData,
    PreparationReport,
)

from .hypothesis import Hypothesis
from .investigation import InvestigationExecutionResult
from .result import HypothesisResult

class ExecutableInvestigation(Protocol):
    @property
    def identifier(self) -> str:
        ...

    def execute(self, hypothesis: Hypothesis, prepared: PreparedData) -> InvestigationExecutionResult[HypothesisResult]:
        ...

@dataclass(frozen=True)
class HypothesisExecutionResult:
    hypothesis: Hypothesis
    preparation_report: PreparationReport

    investigations: tuple[InvestigationExecutionResult[HypothesisResult], ...]

    def get_result(self, investigation_id: str) -> HypothesisResult:
        for investigation in self.investigations:
            if investigation.investigation_id == investigation_id:
                return investigation.result

        raise KeyError(investigation_id)

class HypothesisRunner:
    def __init__(self, preparer: DataPreparer) -> None:
        self._preparer = preparer

    def execute(
            self,
            hypothesis: Hypothesis,
            data: pd.DataFrame,
            investigations: Sequence[ExecutableInvestigation]
        ) -> HypothesisExecutionResult:
        self._validate_investigations(investigations)

        prepared = self._preparer.prepare(data, hypothesis)

        results = tuple(
            investigation.execute(hypothesis, prepared) for investigation in investigations)

        return HypothesisExecutionResult(hypothesis=hypothesis, preparation_report=prepared.report, investigations=results)

    @staticmethod
    def _validate_investigations(investigations: Sequence[ExecutableInvestigation]) -> None:
        if not investigations:
            raise ValueError("A hypothesis must have at least one investigation.")

        identifiers = [investigation.identifier for investigation in investigations]

        if len(identifiers) != len(set(identifiers)):
            raise ValueError("Investigation IDs must be unique within a hypothesis.")
