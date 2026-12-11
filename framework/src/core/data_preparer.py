from dataclasses import dataclass
from typing import Protocol, cast, final

import pandas as pd

from .hypothesis import Hypothesis
from .variable import Variable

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


class DataFramePreparer:
    """Prepare complete cases while letting projects define column rules."""

    @final
    def prepare(self, data: pd.DataFrame, hypothesis: Hypothesis) -> PreparedData:
        """Select, convert and validate columns, then report excluded rows."""
        columns = hypothesis.required_columns
        selected = data.loc[:, list(columns)]
        if not selected.columns.is_unique:
            raise ValueError("Required column names must be unique.")

        source_columns = dict(selected.items())
        validated = {}
        for variable in hypothesis.variables:
            column = self.convert_column(source_columns[variable.name], variable)
            validated[variable.name] = column.where(self.valid_values(column, variable))

        missing_by_columns = {
            name: int(validated[name].isna().sum()) for name in columns
        }
        valid = pd.DataFrame(validated, index=data.index).dropna().astype(
            {variable.name: variable.dtype for variable in hypothesis.variables}
        )
        return PreparedData(
            data=valid,
            report=PreparationReport(
                initial_rows=len(data),
                final_rows=len(valid),
                selected_columns=columns,
                removed_missing_rows=len(data) - len(valid),
                missing_by_columns=missing_by_columns,
                operations=(
                    "Select required columns",
                    "Convert and validate values",
                    "Drop rows with missing or invalid values",
                    "Apply declared column types",
                ),
            ),
        )

    def convert_column(self, column: pd.Series, variable: Variable) -> pd.Series:
        """Coerce numeric and text values before validation; preserve the index."""
        dtype = pd.api.types.pandas_dtype(variable.dtype)
        if pd.api.types.is_integer_dtype(dtype) or pd.api.types.is_float_dtype(dtype):
            # Keep fractions until validation can reject them explicitly.
            return cast(pd.Series, pd.to_numeric(column, errors="coerce"))
        if pd.api.types.is_string_dtype(dtype) and not pd.api.types.is_object_dtype(dtype):
            return column.astype(variable.dtype).where(column.notna())
        return column

    def valid_values(self, column: pd.Series, variable: Variable) -> pd.Series:
        """Apply the variable's constraints and rules to converted values."""
        valid = column.notna()
        if variable.allowed_values is not None:
            valid = valid & column.isin(variable.allowed_values)
        if variable.minimum is not None:
            valid = valid & column.ge(variable.minimum)
        if variable.maximum is not None:
            valid = valid & column.le(variable.maximum)
        for rule in variable.rules:
            valid = valid & rule(column)
        return valid
