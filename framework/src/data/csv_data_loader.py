from dataclasses import dataclass
from pathlib import Path
from urllib.error import URLError

import pandas as pd


class DatasetUnavailableError(RuntimeError):
    """The project could not access any configured source for the dataset."""


@dataclass(frozen=True)
class CsvDataLoader:
    local_path: Path | None = None
    url: str | None = None
    sep: str = ","

    def load(self) -> pd.DataFrame:
        if self.local_path is not None:
            try:
                return pd.read_csv(self.local_path, sep=self.sep)
            except FileNotFoundError:
                pass

        local_instruction = (
            f"Place the CSV at '{self.local_path}'"
            if self.local_path is not None
            else "Set local_path to the location of the CSV"
        )
        if self.url:
            try:
                return pd.read_csv(self.url, sep=self.sep)
            except (URLError, TimeoutError) as error:
                raise DatasetUnavailableError(
                    f"Could not access '{self.url}'. "
                    f"{local_instruction} or check the configured URL."
                ) from error

        raise DatasetUnavailableError(
            f"{local_instruction} or provide a direct URL to the CSV."
        )
