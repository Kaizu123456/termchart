"""Unit tests for ``termchart.data`` (DataSeries).

Run from the project root:
    python -m unittest discover -s tests -v
"""

import unittest

from termchart import DataSeries


class TestDataSeries(unittest.TestCase):
    def setUp(self):
        self.series = DataSeries("sales", [10, 20, 30])

    def test_name_and_values(self):
        self.assertEqual(self.series.name, "sales")
        self.assertEqual(self.series.values, (10.0, 20.0, 30.0))

    def test_len_getitem_iter(self):
        self.assertEqual(len(self.series), 3)
        self.assertEqual(self.series[1], 20.0)
        self.assertEqual(list(self.series), [10.0, 20.0, 30.0])

    def test_repr_contains_name(self):
        self.assertIn("sales", repr(self.series))
        self.assertIn("DataSeries", repr(self.series))

    def test_equality(self):
        self.assertEqual(self.series, DataSeries("sales", [10, 20, 30]))
        self.assertNotEqual(self.series, DataSeries("other", [10, 20, 30]))

    def test_add_concatenates(self):
        combined = self.series + DataSeries("q2", [40])
        self.assertEqual(len(combined), 4)
        self.assertEqual(combined.values[-1], 40.0)
        self.assertEqual(combined.name, "sales+q2")

    def test_statistics(self):
        self.assertEqual(self.series.minimum(), 10.0)
        self.assertEqual(self.series.maximum(), 30.0)
        self.assertEqual(self.series.mean(), 20.0)

    def test_values_are_tuple_read_only(self):
        self.assertIsInstance(self.series.values, tuple)

    def test_rejects_empty_values(self):
        with self.assertRaises(ValueError):
            DataSeries("empty", [])

    def test_rejects_non_numeric_values(self):
        with self.assertRaises(TypeError):
            DataSeries("bad", [1, "twenty", 3])

    def test_rejects_blank_name(self):
        with self.assertRaises(ValueError):
            DataSeries("   ", [1, 2])


if __name__ == "__main__":
    unittest.main()
