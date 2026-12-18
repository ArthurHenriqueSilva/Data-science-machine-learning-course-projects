import unittest

import pandas as pd

from core.data_preparer import DataFramePreparer
from core.hypothesis import Hypothesis
from core.variable import Variable, VariableType


class TestDataFramePreparer(unittest.TestCase):
    def prepare_column(
        self, values: list[object], dtype: str, missing_values: tuple[object, ...] = ()
    ):
        variable = Variable("x", "Example", VariableType.DISCRETE, dtype, missing_values=missing_values)
        hypothesis = Hypothesis("H", "Example", "Example", (variable,))
        data = pd.DataFrame({"x": pd.Series(values, dtype=object)})
        return DataFramePreparer().prepare(data, hypothesis)

    def test_integer_conversion_rejects_fractions_and_nonfinite_values(self):
        result = self.prepare_column([1, 1.0, "1", "1.0", 0, 1.9, "2.5", "inf", None], "int64")
        self.assertEqual(result.data["x"].tolist(), [1, 1, 1, 1, 0])
        self.assertEqual(result.report.invalid_by_columns, {"x": 3})
        self.assertEqual(result.report.source_missing_by_columns, {"x": 1})

    def test_integer_conversion_preserves_precision_and_checks_bounds(self):
        result = self.prepare_column(
            ["9007199254740993", "18446744073709551615", "18446744073709551616", -1, "bad"],
            "UInt64",
        )
        self.assertEqual(result.data["x"].tolist(), [9007199254740993, 18446744073709551615])
        self.assertEqual(result.report.invalid_by_columns, {"x": 3})
        signed = self.prepare_column([-129, -128, 127, 128], "int8")
        self.assertEqual(signed.data["x"].tolist(), [-128, 127])

    def test_numeric_missing_codes_recognize_numeric_and_text_forms(self):
        for dtype in ("int64", "float64"):
            with self.subTest(dtype=dtype):
                result = self.prepare_column([-999, "-999", "-999.0", None, "bad", 0], dtype, (-999,))
                self.assertEqual(result.data["x"].tolist(), [0])
                self.assertEqual(result.report.declared_missing_by_columns, {"x": 3})
                self.assertEqual(result.report.source_missing_by_columns, {"x": 1})
                self.assertEqual(result.report.invalid_by_columns, {"x": 1})
                self.assertEqual(result.report.missing_by_columns, {"x": 5})

    def test_masking_declared_missing_code_preserves_native_integer_precision(self):
        variable = Variable("x", "Example", VariableType.DISCRETE, "uint64", missing_values=(0,))
        hypothesis = Hypothesis("H", "Example", "Example", (variable,))
        data = pd.DataFrame({"x": pd.Series([9007199254740993, 0], dtype="uint64")})
        result = DataFramePreparer().prepare(data, hypothesis)
        self.assertEqual(result.data["x"].tolist(), [9007199254740993])
        self.assertEqual(result.report.declared_missing_by_columns, {"x": 1})

    def test_text_missing_codes_match_literally(self):
        result = self.prepare_column(["-999", "-999.0", 0], "string", ("-999",))
        self.assertEqual(result.data["x"].tolist(), ["-999.0", "0"])
        self.assertEqual(result.report.declared_missing_by_columns, {"x": 1})


if __name__ == "__main__":
    unittest.main()
