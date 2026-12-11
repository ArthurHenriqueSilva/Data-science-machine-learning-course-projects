from abc import ABC, abstractmethod

from.variable import Variable

class Hypothesis(ABC):
    @property
    @abstractmethod
    def identifier(self) -> str:
        ...

    @property
    @abstractmethod
    def title(self) -> str:
        ...

    @property
    @abstractmethod
    def statement(self) -> str:
        ...

    @property
    @abstractmethod
    def variables(self) -> tuple[Variable, ...]:
        ...

    @property
    def required_columns(self) -> tuple[str, ...]:
        return tuple(variable.name
                     for variable in self.variables)
