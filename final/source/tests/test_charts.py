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


class TestChartImprovements(unittest.TestCase):
    """Coverage for the robustness and convenience improvements in charts.py."""

    def setUp(self):
        self.series = DataSeries("temps", [22, 25, 21, 30, 28])

    # -- base-class accessors and validation ----------------------------
    def test_points_property_matches_len(self):
        chart = BarChart("b", self.series)
        self.assertEqual(chart.points, len(self.series))
        self.assertEqual(chart.points, 5)

    def test_theme_must_be_theme_instance(self):
        with self.assertRaises(TypeError):
            BarChart("b", self.series, theme="not-a-theme")

    def test_boolean_dimensions_rejected(self):
        with self.assertRaises(TypeError):
            BarChart("b", self.series, width=True)

    # -- dimension / range validation -----------------------------------
    def test_bar_width_too_small(self):
        with self.assertRaises(ValueError):
            BarChart("b", self.series, width=3)

    def test_line_height_too_small(self):
        with self.assertRaises(ValueError):
            LineChart("l", self.series, height=1)

    def test_histogram_bins_zero_rejected(self):
        with self.assertRaises(ValueError):
            Histogram("h", self.series, bins=0)

    def test_histogram_width_too_small(self):
        with self.assertRaises(ValueError):
            Histogram("h", self.series, width=4)

    def test_scatter_dimensions_validated(self):
        x = DataSeries("x", [1, 2, 3])
        y = DataSeries("y", [3, 1, 2])
        with self.assertRaises(ValueError):
            ScatterChart("s", x, y, width=2)
        with self.assertRaises(ValueError):
            ScatterChart("s", x, y, height=1)

    # -- bar chart labels ------------------------------------------------
    def test_long_label_rendered_in_full(self):
        names = ["Mon", "Tuesday-longest-label", "Wed"]
        chart = BarChart(
            "days", DataSeries("v", [3, 9, 5]), labels=names, width=20
        )
        self.assertIn("Tuesday-longest-label", chart.render())

    # -- histogram percentages and single-bin edge case ------------------
    def test_histogram_shows_percentage_and_total(self):
        output = Histogram(
            "Age", DataSeries("ages", [1, 2, 2, 3, 3, 3, 4]), bins=3
        ).render()
        self.assertIn("%", output)
        self.assertIn("total:", output)

    def test_histogram_single_bin_safe(self):
        output = Histogram("All", DataSeries("c", [4, 4, 4]), bins=1).render()
        self.assertIn("All", output)
        self.assertIn("total:", output)

    # -- line / scatter overlap handling --------------------------------
    def test_line_repeated_points_render(self):
        output = LineChart(
            "Flat", DataSeries("flat", [5, 5, 5, 5, 5]), width=8, height=4
        ).render()
        self.assertIsInstance(output, str)
        self.assertIn("Flat", output)

    def test_scatter_collocated_points_render(self):
        output = ScatterChart(
            "Cluster",
            DataSeries("x", [1, 1, 1, 2]),
            DataSeries("y", [2, 2, 2, 5]),
            width=10,
            height=4,
        ).render()
        self.assertIn("points: 4", output)

    # -- Figure extras ---------------------------------------------------
    def test_figure_indexing(self):
        figure = Figure("F")
        first = BarChart("first", self.series)
        second = LineChart("second", self.series)
        figure.add(first).add(second)
        self.assertIs(figure[0], first)
        self.assertIs(figure[1], second)

    def test_figure_remove_and_clear(self):
        figure = Figure("F")
        first = BarChart("first", self.series)
        second = LineChart("second", self.series)
        figure.add(first).add(second)
        figure.remove(second)
        self.assertEqual(len(figure), 1)
        figure.clear()
        self.assertEqual(len(figure), 0)

    def test_figure_custom_separator(self):
        figure = Figure("F")
        figure.add(BarChart("first", self.series))
        figure.add(LineChart("second", self.series))
        self.assertIn("----------", figure.render(separator="-" * 10))


if _name_ == "_main_":
    unittest.main()
