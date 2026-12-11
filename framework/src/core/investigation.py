from dataclasses import dataclass
from typing import Generic, TypeVar

from .analyzer import HypothesisAnalyzer
from .data_preparer import PreparedData
from .hypothesis import Hypothesis
from .presenter import ResultPresenter
from .result import HypothesisResult

TResult = TypeVar(
            "TResult",
            bound=HypothesisResult)

TResult_co = TypeVar(
            "TResult_co",
            bound=HypothesisResult,
            covariant=True)

@dataclass(frozen=True)
class InvestigationExecutionResult(Generic[TResult_co]):
    investigation_id: str
    description: str
    result: TResult_co

@dataclass(frozen=True)
class Investigation(Generic[TResult]):
    identifier: str
    description: str

    analyzer: HypothesisAnalyzer[TResult]

    presenters: tuple[ResultPresenter[TResult], ...] = ()

    def analyze(self, hypothesis: Hypothesis, prepared: PreparedData) -> TResult:
        return self.analyzer.analyze(hypothesis, prepared.data.copy())

    def present(self, result: TResult) -> None:
        for presenter in self.presenters:
            presenter.present(result)

    def execute(
            self,
            hypothesis: Hypothesis,
            prepared: PreparedData
        ) -> InvestigationExecutionResult[TResult]:
        result = self.analyze(hypothesis, prepared)

        self.present(result)

        return InvestigationExecutionResult(
            investigation_id=self.identifier,
            description=self.description,
            result=result)
