from dataclasses import dataclass
from enum import Enum

from .column_rule import ColumnRule

class VariableType(Enum):
    NOMINAL = "nominal"
    ORDINAL = "ordinal"
    DISCRETE = "discrete"
    CONTINUOUS = "continuous"

@dataclass(frozen=True)
class Variable:
    name: str
    description: str
    statistical_type: VariableType
    dtype: str

    unit: str | None = None
    minimum: float | None = None
    maximum: float | None = None

    allowed_values: tuple[object, ...] | None = None
    missing_values: tuple[object, ...] = ()

    categories: tuple[tuple[int | str, str], ...] = ()

    rules: tuple[ColumnRule, ...] = ()

    def label_for(self, value: int | str) -> str:
        return dict(self.categories).get(value, str(value))
