from typing import Protocol, TypeVar

import pandas as pd

from .hypothesis import Hypothesis
from .result import HypothesisResult

TResult = TypeVar("TResult", bound=HypothesisResult, covariant=True)

class HypothesisAnalyzer(Protocol[TResult]):
    def analyze(
            self,
            hypothesis: Hypothesis,
            data: pd.DataFrame
    ) -> TResult:
        ...
