from csv import Error as CsvDialectError, Sniffer
from dataclasses import dataclass
from io import BytesIO
from pathlib import Path, PurePosixPath
from typing import IO
from urllib.error import URLError
from urllib.parse import urlsplit
from urllib.request import urlopen
from zipfile import BadZipFile, ZipFile

import pandas as pd

from core.dataset import Dataset


class DatasetUnavailableError(RuntimeError):
    """The project could not access any configured source for the dataset."""


@dataclass(frozen=True)
class CsvDataLoader:
    """Read a local CSV first, then try a CSV or ZIP URL."""

    local_path: Path | None = None
    url: str | None = None
    sep: str | None = None
    archive_member: str | None = None

    @classmethod
    def from_dataset(
        cls, dataset: Dataset, *, sep: str | None = None, archive_member: str | None = None
    ) -> "CsvDataLoader":
        """Use the sources declared in a dataset."""
        return cls(
            local_path=dataset.local_path,
            url=dataset.url,
            sep=sep,
            archive_member=archive_member,
        )

    def load(self) -> pd.DataFrame:
        if self.local_path is not None:
            try:
                stream = self.local_path.open("rb")
            except FileNotFoundError:
                pass
            else:
                with stream:
                    return self._read_csv(stream)

        local_instruction = (
            f"Place the CSV at '{self.local_path}'"
            if self.local_path is not None
            else "Set local_path to the location of the CSV"
        )
        if self.url:
            try:
                return self._load_remote(self.url)
            except (URLError, TimeoutError) as error:
                raise DatasetUnavailableError(
                    f"Could not access '{self.url}'. "
                    f"{local_instruction} or check the configured URL."
                ) from error

        raise DatasetUnavailableError(
            f"{local_instruction} or configure a URL for the dataset."
        )

    def _read_csv(self, stream: IO[bytes]) -> pd.DataFrame:
        separator = self.sep
        if separator is None:
            header = stream.readline().decode("utf-8-sig")
            stream.seek(0)
            try:
                separator = Sniffer().sniff(header, delimiters=",;\t|").delimiter
            except CsvDialectError:
                separator = ","
        return pd.read_csv(stream, sep=separator)

    def _load_remote(self, url: str) -> pd.DataFrame:
        with urlopen(url, timeout=30) as response:
            data = BytesIO(response.read())

        if self.archive_member is None and not urlsplit(url).path.lower().endswith(".zip"):
            return self._read_csv(data)

        try:
            with ZipFile(data) as archive:
                member = self._select_csv(archive, url)
                with archive.open(member) as csv:
                    return self._read_csv(csv)
        except (BadZipFile, KeyError) as error:
            raise DatasetUnavailableError(
                f"Could not read a CSV from '{url}'. Check the ZIP URL and CSV member name."
            ) from error

    def _select_csv(self, archive: ZipFile, url: str) -> str:
        if self.archive_member is not None:
            return self.archive_member

        csv_members = [
            name for name in archive.namelist()
            if PurePosixPath(name).suffix.lower() == ".csv"
        ]
        if self.local_path is not None:
            csv_members = [
                name for name in csv_members
                if PurePosixPath(name).name == self.local_path.name
            ]
        if len(csv_members) == 1:
            return csv_members[0]

        raise DatasetUnavailableError(
            f"Could not identify a single CSV in '{url}'. "
            "Set local_path to the expected CSV filename or specify archive_member."
        )
