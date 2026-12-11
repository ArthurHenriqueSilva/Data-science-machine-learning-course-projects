from typing import Protocol, TypeVar

from .result import HypothesisResult

TResult = TypeVar("TResult", bound=HypothesisResult, contravariant=True)

class ResultPresenter(Protocol[TResult]):
    def present(self, result: TResult) -> None:
        ...
