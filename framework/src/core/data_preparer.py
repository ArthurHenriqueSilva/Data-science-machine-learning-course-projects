from dataclasses import dataclass, field
from decimal import Decimal, InvalidOperation
from typing import Protocol, cast, final

import numpy as np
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
    source_missing_by_columns: dict[str, int] = field(default_factory=dict)
    declared_missing_by_columns: dict[str, int] = field(default_factory=dict)
    invalid_by_columns: dict[str, int] = field(default_factory=dict)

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
        validated: dict[str, pd.Series] = {}
        source_missing_by_columns: dict[str, int] = {}
        declared_missing_by_columns: dict[str, int] = {}
        invalid_by_columns: dict[str, int] = {}
        for variable in hypothesis.variables:
            name = variable.name
            original = source_columns[name]
            dtype = pd.api.types.pandas_dtype(variable.dtype)

            source_missing = original.isna()
            declared_missing = self._declared_missing(original, variable) & ~source_missing
            absent = source_missing | declared_missing
            is_integer = pd.api.types.is_integer_dtype(dtype)
            # Masking a NumPy integer Series can cast the remaining values to floats.
            input_column = original.astype(object) if is_integer and absent.any() else original
            column = self.convert_column(input_column.mask(absent), variable)
            if is_integer:
                bounds = np.iinfo(getattr(dtype, "numpy_dtype", dtype))
                column = pd.Series(
                    [_checked_integer(value, int(bounds.min), int(bounds.max)) for value in column],
                    index=column.index,
                    dtype=object,
                )

            valid = self.valid_values(column, variable).fillna(False) & ~absent
            validated[name] = column.where(valid)
            source_missing_by_columns[name] = int(source_missing.sum())
            declared_missing_by_columns[name] = int(declared_missing.sum())
            invalid_by_columns[name] = int((~absent & ~valid).sum())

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
                source_missing_by_columns=source_missing_by_columns,
                declared_missing_by_columns=declared_missing_by_columns,
                invalid_by_columns=invalid_by_columns,
                operations=(
                    "Select required columns",
                    "Recognize declared missing values",
                    "Convert and validate values",
                    "Drop rows with missing or invalid values",
                    "Apply declared column types",
                ),
            ),
        )

    def convert_column(self, column: pd.Series, variable: Variable) -> pd.Series:
        """Coerce numeric and text values before validation; preserve the index."""
        dtype = pd.api.types.pandas_dtype(variable.dtype)
        if pd.api.types.is_integer_dtype(dtype):
            # Parse exactly so very large integers are not rounded through a float.
            return column.map(_finite_decimal)
        if pd.api.types.is_float_dtype(dtype):
            return cast(pd.Series, pd.to_numeric(column, errors="coerce"))
        if pd.api.types.is_string_dtype(dtype) and not pd.api.types.is_object_dtype(dtype):
            return column.astype(variable.dtype).where(column.notna())
        return column

    @staticmethod
    def _declared_missing(column: pd.Series, variable: Variable) -> pd.Series:
        missing = column.isin(variable.missing_values)
        dtype = pd.api.types.pandas_dtype(variable.dtype)
        if variable.missing_values and (
            pd.api.types.is_integer_dtype(dtype) or pd.api.types.is_float_dtype(dtype)
        ):
            codes = {_finite_decimal(value) for value in variable.missing_values} - {None}
            if codes:
                literal_codes = [value for value in variable.missing_values if _finite_decimal(value) is None]
                missing = column.isin(literal_codes) | column.map(_finite_decimal).isin(codes)
        return missing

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



def _finite_decimal(value: object) -> Decimal | None:
    try:
        if isinstance(value, (bool, np.bool_)):
            return Decimal(int(value))
        number = Decimal(str(value))
    except InvalidOperation:
        return None
    return number if number.is_finite() else None


def _checked_integer(value: object, minimum: int, maximum: int) -> int | None:
    number = _finite_decimal(value)
    if number is None or not minimum <= number <= maximum:
        return None
    if number != number.to_integral_value():
        return None
    return int(number)
