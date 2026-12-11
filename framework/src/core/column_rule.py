from collections.abc import Callable

import pandas as pd


# A rule returns a boolean mask aligned to the converted column.
ColumnRule = Callable[[pd.Series], pd.Series]


def whole_numbers(column: pd.Series) -> pd.Series:
    """Accept numeric values with no fractional part."""
    return column.mod(1).eq(0)
