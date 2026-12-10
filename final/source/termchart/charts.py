"""

Structure
---------
Chart (abstract base)
BarChart      – horizontal bars for measured values
LineChart     – values plotted against their index
Histogram     – frequency bins computed from raw data
ScatterChart  – x/y point cloud
"""

from __future__ import annotations

from abc import ABC, abstractmethod
from typing import List, Optional, Sequence

from .data import DataSeries
from .theme import Theme
from .utils import bin_counts, scale


class Chart(ABC):
    """Base class for all charts."""

    def __init__(
        self,
        title: str,
        series: DataSeries,
        theme: Optional[Theme] = None
    ):
        if not isinstance(title, str) or not title.strip():
            raise ValueError("chart title must be a non-empty string")

        if not isinstance(series, DataSeries):
            raise TypeError("series must be a DataSeries instance")

        if theme is not None and not isinstance(theme, Theme):
            raise TypeError("theme must be a Theme instance")

        self._title = title.strip()
        self._series = series
        self._theme = theme if theme is not None else Theme.default()

    @property
    def title(self) -> str:
        return self._title

    @property
    def series(self) -> DataSeries:
        return self._series

    @property
    def theme(self) -> Theme:
        return self._theme

    @abstractmethod
    def render(self) -> str:
        """Return the chart as a string."""

    def show(self) -> None:
        """Print the chart."""
        print(self.render())

    def _header(self) -> str:
        """Create the chart title and underline."""
        rule_length = max(14, len(self._title) + 4)
        rule = self._theme.axis * rule_length

        return f"{self._title}\n{rule}"

    def __repr__(self) -> str:
        return (
            f"{type(self).__name__}"
            f"(title={self._title!r}, points={len(self._series)})"
        )

    def __str__(self) -> str:
        return self.render()

    def __lt__(self, other: object) -> bool:
        """Compare charts based on their number of data points."""
        if not isinstance(other, Chart):
            return NotImplemented

        return len(self._series) < len(other._series)


class BarChart(Chart):
    """Display measured values using horizontal bars."""

    def __init__(
        self,
        title: str,
        series: DataSeries,
        theme: Optional[Theme] = None,
        width: int = 40,
        labels: Optional[Sequence[str]] = None
    ):
        super().__init__(title, series, theme)

        if not isinstance(width, int) or isinstance(width, bool) or width < 5:
            raise ValueError("width must be an integer of at least 5")

        if labels is not None and len(labels) != len(series):
            raise ValueError("labels length must match the number of values")

        self._width = width

        if labels is not None:
            self._labels = [str(label) for label in labels]
        else:
            self._labels = [
                f"#{i + 1}" for i in range(len(series))
            ]

    @property
    def labels(self) -> List[str]:
        """Return a copy of the chart labels."""
        return list(self._labels)

    def render(self) -> str:
        values = self._series.values

        minimum = min(values)
        maximum = max(values)

        low = min(0, minimum)
        high = max(0, maximum)

        if high == low:
            zero_position = self._width // 2
        else:
            zero_position = round(
                (0 - low) / (high - low) * self._width
            )

        lines = [self._header()]

        for label, value in zip(self._labels, values):
            bar_line = [" "] * (self._width + 1)

            bar_line[zero_position] = "|"

            if high != low:
                end_position = round(
                    (value - low) / (high - low) * self._width
                )
            else:
                end_position = zero_position

            if end_position > zero_position:
                for position in range(
                    zero_position + 1, end_position + 1
                ):
                    bar_line[position] = self._theme.bar

            elif end_position < zero_position:
                for position in range(
                    end_position, zero_position
                ):
                    bar_line[position] = self._theme.bar

            lines.append(
                f"{label:>10} | {''.join(bar_line)} {value:g}"
            )

        lines.append(
            f"scale: {minimum:g} -> {maximum:g} "
            f"({self._width} columns)"
        )

        return "\n".join(lines)


class LineChart(Chart):
    """Display values as a line based on their index."""

    def __init__(
        self,
        title: str,
        series: DataSeries,
        theme: Optional[Theme] = None,
        width: int = 40,
        height: int = 10
    ):
        super().__init__(title, series, theme)

        if not isinstance(width, int) or isinstance(width, bool) or width < 5:
            raise ValueError("width must be an integer of at least 5")

        if not isinstance(height, int) or isinstance(height, bool) or height < 3:
            raise ValueError("height must be an integer of at least 3")

        self._width = width
        self._height = height

    def render(self) -> str:
        values = list(self._series.values)

        cols = self._width
        rows = self._height

        grid = [[" "] * cols for _ in range(rows)]

        minimum = min(values)
        maximum = max(values)

        points = []

        for index, value in enumerate(values):
            if len(values) == 1:
                col = 0
            else:
                col = scale(index, 0, len(values) - 1, 0, cols - 1)

            if minimum == maximum:
                row = rows // 2
            else:
                row = scale(value, minimum, maximum, rows - 1, 0)

            points.append((col, row))

        for i in range(len(points) - 1):
            x1, y1 = points[i]
            x2, y2 = points[i + 1]

            steps = max(abs(x2 - x1), abs(y2 - y1))

            if steps == 0:
                grid[y1][x1] = self._theme.marker
                continue

            for step in range(steps + 1):
                progress = step / steps

                col = round(x1 + (x2 - x1) * progress)
                row = round(y1 + (y2 - y1) * progress)

                grid[row][col] = self._theme.marker

        for col, row in points:
            grid[row][col] = self._theme.marker

        lines = [self._header()]

        for row in grid:
            lines.append(
                f"{self._theme.corner}{''.join(row)}"
            )

        lines.append(
            f"{self._theme.corner}{self._theme.axis * cols}"
        )

        lines.append(
            f"y: {minimum:g} .. {maximum:g} | x: 1 .. {len(values)}"
        )

        return "\n".join(lines)


class Histogram(Chart):
    """Display how often values appear within different intervals."""

    def __init__(
        self,
        title: str,
        series: DataSeries,
        theme: Optional[Theme] = None,
        bins: int = 10,
        width: int = 40
    ):
        super().__init__(title, series, theme)

        if not isinstance(bins, int) or isinstance(bins, bool) or bins < 1:
            raise ValueError("bins must be a positive integer")

        if not isinstance(width, int) or isinstance(width, bool) or width < 5:
            raise ValueError("width must be an integer of at least 5")

        self._bins = bins
        self._width = width

    def render(self) -> str:
        edges, counts = bin_counts(
            self._series.values,
            self._bins
        )

        maximum_count = max(counts) if counts else 0

        lines = [self._header()]

        for index, count in enumerate(counts):
            lower = edges[index]
            upper = edges[index + 1]

            if maximum_count > 0:
                bar_length = scale(
                    count,
                    0,
                    maximum_count,
                    0,
                    self._width
                )
            else:
                bar_length = 0

            bar = self._theme.bar * bar_length

            lines.append(
                f"[{lower:7.2f},{upper:7.2f}) | {bar} {count}"
            )

        return "\n".join(lines)


class ScatterChart(Chart):
    """Display the relationship between x and y values."""

    def __init__(
        self,
        title: str,
        x: DataSeries,
        y: DataSeries,
        theme: Optional[Theme] = None,
        width: int = 40,
        height: int = 12
    ):
        if not isinstance(x, DataSeries) or not isinstance(y, DataSeries):
            raise TypeError("x and y must both be DataSeries instances")

        if len(x) != len(y):
            raise ValueError("x and y must have equal length")

        if not isinstance(width, int) or isinstance(width, bool) or width < 5:
            raise ValueError("width must be an integer of at least 5")

        if not isinstance(height, int) or isinstance(height, bool) or height < 3:
            raise ValueError("height must be an integer of at least 3")

        super().__init__(title, x, theme)

        self._x = x
        self._y = y
        self._width = width
        self._height = height

    @property
    def x(self) -> DataSeries:
        return self._x

    @property
    def y(self) -> DataSeries:
        return self._y

    def render(self) -> str:
        cols = self._width
        rows = self._height

        grid = [[" "] * cols for _ in range(rows)]

        xs = self._x.values
        ys = self._y.values

        xmin = min(xs)
        xmax = max(xs)

        ymin = min(ys)
        ymax = max(ys)

        for xv, yv in zip(xs, ys):

            if xmin == xmax:
                col = cols // 2
            else:
                col = scale(xv, xmin, xmax, 0, cols - 1)

            if ymin == ymax:
                row = rows // 2
            else:
                row = scale(yv, ymin, ymax, rows - 1, 0)

            grid[row][col] = self._theme.marker

        lines = [self._header()]

        for row in grid:
            lines.append(
                f"{self._theme.corner}{''.join(row)}"
            )

        lines.append(
            f"{self._theme.corner}{self._theme.axis * cols}"
        )

        lines.append(
            f"x: {xmin:g}..{xmax:g}  "
            f"y: {ymin:g}..{ymax:g}  "
            f"points: {len(xs)}"
        )

        return "\n".join(lines)


class Figure:
    """Container that holds and displays multiple charts."""

    def __init__(self, title: str = "Figure"):
        if not isinstance(title, str) or not title.strip():
            raise ValueError("figure title must be a non-empty string")

        self._title = title.strip()
        self._charts: List[Chart] = []

    @property
    def title(self) -> str:
        return self._title

    @property
    def charts(self) -> tuple:
        return tuple(self._charts)

    def add(self, chart: Chart) -> "Figure":
        """Add a chart to the figure."""
        if not isinstance(chart, Chart):
            raise TypeError("add() expects a Chart instance")

        self._charts.append(chart)

        return self

    def render(self) -> str:
        """Render all charts together."""
        separator = "=" * 56

        parts = [f"## {self._title} ##"]

        for chart in self._charts:
            parts.append(chart.render())

        return ("\n" + separator + "\n").join(parts)

    def show(self) -> None:
        print(self.render())

    def __len__(self) -> int:
        return len(self._charts)

    def __iter__(self):
        return iter(self._charts)

    def __repr__(self) -> str:
        return (
            f"Figure(title={self._title!r}, "
            f"charts={len(self._charts)})"
        )
