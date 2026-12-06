"""Unit tests for the chart hierarchy and Figure composition.

Covers inheritance (every chart subclasses Chart), polymorphism (each
concrete chart overrides ``render``), operator overloading (``__lt__``),
dunder methods, and encapsulation validation.
"""

import unittest

from termchart import (
    BarChart,
    DataSeries,
    Figure,
    Histogram,
    LineChart,
    ScatterChart,
    Theme,
)
from termchart.charts import Chart


class TestChartHierarchy(unittest.TestCase):
    def setUp(self):
        self.series = DataSeries("temps", [22, 25, 21, 30, 28])

    # -- inheritance + polymorphism ------------------------------------
    def test_each_chart_is_a_chart(self):
        charts = [
            BarChart("bar", self.series),
            LineChart("line", self.series),
            Histogram("hist", self.series),
            ScatterChart("scatter", DataSeries("x", [1, 2, 3]), DataSeries("y", [3, 1, 2])),
        ]
        for chart in charts:
            self.assertIsInstance(chart, Chart)

    def test_render_returns_string_for_each_subclass(self):
        charts = [
            BarChart("bar", self.series),
            LineChart("line", self.series),
            Histogram("hist", self.series),
        ]
        for chart in charts:
            self.assertIsInstance(chart.render(), str)
            self.assertIn(chart.title, chart.render())

    # -- concrete renderers --------------------------------------------
    def test_bar_contains_labels_and_bars(self):
        chart = BarChart(
            "Temps",
            self.series,
            labels=["Mon", "Tue", "Wed", "Thu", "Fri"],
            width=20,
        )
        output = chart.render()
        self.assertIn("Mon", output)
        self.assertIn(Theme.default().bar, output)

    def test_line_contains_markers(self):
        output = LineChart("Trend", self.series).render()
        self.assertIn(Theme.default().marker, output)

    def test_histogram_bins_output(self):
        ages = DataSeries("ages", [1, 2, 2, 3, 3, 3, 4, 4, 5])
        output = Histogram("Age", ages, bins=3).render()
        self.assertIn("Age", output)
        self.assertIn(")", output)  # bin range labels

    def test_scatter_output(self):
        x = DataSeries("x", [1, 2, 3, 4])
        y = DataSeries("y", [2, 4, 1, 5])
        output = ScatterChart("Cloud", x, y).render()
        self.assertIn("Cloud", output)
        self.assertIn("points: 4", output)

    # -- dunder methods -------------------------------------------------
    def test_repr_and_str(self):
        chart = BarChart("repr-test", self.series)
        self.assertIn("BarChart", repr(chart))
        self.assertIsInstance(str(chart), str)

    def test_lt_operator_overload(self):
        small = BarChart("small", DataSeries("a", [1, 2]))
        large = BarChart("large", DataSeries("b", [1, 2, 3, 4]))
        self.assertLess(small, large)
        self.assertGreater(large, small)

    # -- composition: Figure contains Charts ----------------------------
    def test_figure_add_and_len(self):
        figure = Figure("Dashboard")
        figure.add(BarChart("bar", self.series)).add(LineChart("line", self.series))
        self.assertEqual(len(figure), 2)
        self.assertIn("Dashboard", figure.render())

    def test_figure_iterates_charts(self):
        figure = Figure("D")
        chart = BarChart("bar", self.series)
        figure.add(chart)
        self.assertIn(chart, list(figure))

    def test_figure_rejects_non_chart(self):
        figure = Figure("D")
        with self.assertRaises(TypeError):
            figure.add("not a chart")

    # -- validation / encapsulation ------------------------------------
    def test_labels_length_must_match(self):
        with self.assertRaises(ValueError):
            BarChart("bad", self.series, labels=["only-one"])

    def test_scatter_requires_equal_lengths(self):
        with self.assertRaises(ValueError):
            ScatterChart(
                "bad",
                DataSeries("x", [1, 2]),
                DataSeries("y", [1]),
            )

    def test_scatter_requires_series_objects(self):
        with self.assertRaises(TypeError):
            ScatterChart("bad", [1, 2], [3, 4])

    def test_blank_title_rejected(self):
        with self.assertRaises(ValueError):
            BarChart("   ", self.series)


if __name__ == "__main__":
    unittest.main()
