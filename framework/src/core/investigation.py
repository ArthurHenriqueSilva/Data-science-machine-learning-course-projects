from dataclasses import dataclass
from typing import Generic, TypeVar

from .analyzer import HypothesisAnalyzer
from .data_preparer import PreparedData
from .data_transformer import DataTransformer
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
    transformer: DataTransformer | None = None

    def analyze(self, hypothesis: Hypothesis, prepared: PreparedData) -> TResult:
        data = prepared.data.copy()
        if self.transformer is not None:
            data = self.transformer.transform(data)
        return self.analyzer.analyze(hypothesis, data)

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
