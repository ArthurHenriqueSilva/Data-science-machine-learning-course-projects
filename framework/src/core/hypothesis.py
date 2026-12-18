from dataclasses import dataclass

from .variable import Variable


@dataclass(frozen=True)
class Hypothesis:
    identifier: str
    title: str
    statement: str
    variables: tuple[Variable, ...]

    @property
    def required_columns(self) -> tuple[str, ...]:
        return tuple(variable.name for variable in self.variables)
