from typing import Protocol

import pandas as pd

class DataLoader(Protocol):
    def load(self) -> pd.DataFrame:
        ...
