"""Chart hierarchy for termchart..

Structure
---------
``Chart`` (abstract base)
├── ``BarChart``      – horizontal bars for measured values
├── ``LineChart``     – values plotted against their index
├── ``Histogram``     – frequency bins computed from raw data
└── ``ScatterChart``  – x/y point cloud

``Figure`` is a composition container that holds many ``Chart`` objects.

Polymorphism: every subclass overrides ``render()``, so a list of mixed
charts can be rendered through the same interface.
"""

from _future_ import annotations

from abc import ABC, abstractmethod
from typing import List, Optional, Sequence

from .data import DataSeries
from .theme import Theme
from .utils import bin_counts, scale


def _as_min_int(label: str, value: object, minimum: int) -> int:
    """Validate an integer dimension: reject booleans, floats, and too-small values."""
    if isinstance(value, bool) or not isinstance(value, int):
        raise TypeError(f"{label} must be an integer")
    if value < minimum:
        raise ValueError(f"{label} must be >= {minimum}")
    return value


class Chart(ABC):
    """Abstract base class for every termchart visualization.

    Composition: a ``Chart`` owns a :class:`DataSeries` and a :class:`Theme`.
    Encapsulation: the wrapped objects are stored as protected attributes
    and exposed through read-only ``@property`` accessors.
    """

    def __init__(self, title: str, series: DataSeries, theme: Optional[Theme] = None):
        if not isinstance(title, str) or not title.strip():
            raise ValueError("chart title must be a non-empty string")
        if not isinstance(series, DataSeries):
            raise TypeError("series must be a DataSeries instance")
        if theme is not None and not isinstance(theme, Theme):
            raise TypeError("theme must be a Theme instance")
        self._title: str = title.strip()
        self._series: DataSeries = series
        self._theme: Theme = theme if theme is not None else Theme.default()

    # ------------------------------------------------------------------
    # Accessors
    # ------------------------------------------------------------------
    @property
    def title(self) -> str:
        """Chart title (read-only)."""
        return self._title

    @property
    def series(self) -> DataSeries:
        """The data series this chart renders (read-only)."""
        return self._series

    @property
    def theme(self) -> Theme:
        """Visual theme used when rendering (read-only)."""
        return self._theme

    @property
    def points(self) -> int:
        """Number of data points held by the chart."""
        return len(self._series)

    # ------------------------------------------------------------------
    # Polymorphic interface
    # ------------------------------------------------------------------
    @abstractmethod
    def render(self) -> str:
        """Return the chart as a printable multi-line string."""

    def show(self) -> None:
        """Print the rendered chart to standard output."""
        print(self.render())

    def _header(self) -> str:
        """Build a title line with an underline rule."""
        rule = self._theme.axis * max(14, len(self._title) + 4)
        return f"{self._title}\n{rule}"

    # ------------------------------------------------------------------
    # Dunder methods
    # ------------------------------------------------------------------
    def __repr__(self) -> str:
        """Developer-facing representation with type, title, point count."""
        return f"{type(self).__name__}(title={self._title!r}, points={self.points})"

    def __str__(self) -> str:
        """``str(chart)`` returns the rendered chart."""
        return self.render()

    def __lt__(self, other: object) -> bool:
        """Operator overloading: compare charts by how many points they hold."""
        if not isinstance(other, Chart):
            return NotImplemented
        return self.points < other.points


class BarChart(Chart):
    """Horizontal bar chart, one bar per data point."""

    def __init__(
        self,
        title: str,
        series: DataSeries,
        theme: Optional[Theme] = None,
        width: int = 40,
        labels: Optional[Sequence[str]] = None,
    ):
        super().__init__(title, series, theme)
        self._width: int = _as_min_int("width", width, 5)
        if labels is not None and len(labels) != len(series):
            raise ValueError("labels length must match the number of values")
        self._labels: List[str] = (
            [str(label) for label in labels]
            if labels is not None
            else [f"#{i + 1}" for i in range(len(series))]
        )

    @property
    def labels(self) -> List[str]:
        """Category labels shown on the left of each bar."""
        return list(self._labels)

    def render(self) -> str:
        values = self._series.values
        vmin, vmax = min(values), max(values)
        # Positive series use a zero baseline; a fully non-positive series
        # scales between its own extremes so bars are never all empty.
        low, high = (0, vmax) if vmax > 0 else (vmax, vmin)
        label_width = max(10, max((len(label) for label in self._labels), default=10))
        lines = [self._header()]
        for label, value in zip(self._labels, values):
            length = scale(value, low, high, 0, self._width)
            bar = self._theme.bar * length
            lines.append(f"{label:>{label_width}} | {bar} {value:g}")
        lines.append(f"scale: {low:g} -> {high:g} ({self._width} columns)")
        return "\n".join(lines)


class LineChart(Chart):
    """ASCII line chart: values plotted against their zero-based index."""

    def __init__(
        self,
        title: str,
        series: DataSeries,
        theme: Optional[Theme] = None,
        width: int = 40,
        height: int = 10,
    ):
        super().__init__(title, series, theme)
        self._width: int = _as_min_int("width", width, 5)
        self._height: int = _as_min_int("height", height, 3)

    def render(self) -> str:
        values = list(self._series.values)
        n = len(values)
        cols, rows = self._width, self._height
        counts = [[0] * cols for _ in range(rows)]
        vmin, vmax = min(values), max(values)
        for i, value in enumerate(values):
            col = 0 if n == 1 else scale(i, 0, n - 1, 0, cols - 1)
            row = scale(value, vmin, vmax, rows - 1, 0)
            counts[row][col] += 1

        lines = [self._header()]
        for row_counts in counts:
            cells = [
                str(n) if n > 1 else (self._theme.marker if n == 1 else " ")
                for n in row_counts
            ]
            lines.append(f"{self._theme.corner}{''.join(cells)}")
        lines.append(f"{self._theme.corner}{self._theme.axis * cols}")
        lines.append(f"y: {vmin:g} .. {vmax:g} | x: 1 .. {n}")
        return "\n".join(lines)


class Histogram(Chart):
    """Frequency histogram: raw values grouped into equal-width bins."""

    def __init__(
        self,
        title: str,
        series: DataSeries,
        theme: Optional[Theme] = None,
        bins: int = 10,
        width: int = 40,
    ):
        super().__init__(title, series, theme)
        self._bins: int = _as_min_int("bins", bins, 1)
        self._width: int = _as_min_int("width", width, 5)

    def render(self) -> str:
        edges, counts = bin_counts(self._series.values, self._bins)
        total = sum(counts)
        cmax = max(counts) if counts else 0
        lines = [self._header()]
        for index, count in enumerate(counts):
            lo, hi = edges[index], edges[index + 1]
            length = scale(count, 0, cmax, 0, self._width) if cmax > 0 else 0
            pct = f"{100.0 * count / total:3.0f}%" if total else "  0%"
            lines.append(
                f"[{lo:7.2f},{hi:7.2f}) | {self._theme.bar * length} {count:>2} ({pct})"
            )
        lines.append(f"total: {total} values in {self._bins} bins")
        return "\n".join(lines)


class ScatterChart(Chart):
    """Two-dimensional ASCII scatter plot: x-series versus y-series."""

    def __init__(
        self,
        title: str,
        x: DataSeries,
        y: DataSeries,
        theme: Optional[Theme] = None,
        width: int = 40,
        height: int = 12,
    ):
        if not isinstance(x, DataSeries) or not isinstance(y, DataSeries):
            raise TypeError("x and y must both be DataSeries instances")
        if len(x) != len(y):
            raise ValueError("x and y must have equal length")
        super().__init__(title, x, theme)
        self._x: DataSeries = x
        self._y: DataSeries = y
        self._width: int = _as_min_int("width", width, 5)
        self._height: int = _as_min_int("height", height, 3)

    @property
    def x(self) -> DataSeries:
        """Horizontal-axis series."""
        return self._x

    @property
    def y(self) -> DataSeries:
        """Vertical-axis series."""
        return self._y

    def render(self) -> str:
        cols, rows = self._width, self._height
        counts = [[0] * cols for _ in range(rows)]
        xs, ys = self._x.values, self._y.values
        xmin, xmax = min(xs), max(xs)
        ymin, ymax = min(ys), max(ys)
        for xv, yv in zip(xs, ys):
            col = 0 if xmax == xmin else scale(xv, xmin, xmax, 0, cols - 1)
            row = 0 if ymax == ymin else scale(yv, ymin, ymax, rows - 1, 0)
            counts[row][col] += 1

        lines = [self._header()]
        for row_counts in counts:
            cells = [
                str(n) if n > 1 else (self._theme.marker if n == 1 else " ")
                for n in row_counts
            ]
            lines.append(f"{self._theme.corner}{''.join(cells)}")
        lines.append(f"{self._theme.corner}{self._theme.axis * cols}")
        lines.append(
            f"x: {xmin:g}..{xmax:g}  y: {ymin:g}..{ymax:g}  points: {len(xs)}"
        )
        return "\n".join(lines)


class Figure:
    """Composition container: renders a titled group of charts together."""

    def __init__(self, title: str = "Figure"):
        if not isinstance(title, str) or not title.strip():
            raise ValueError("figure title must be a non-empty string")
        self._title: str = title.strip()
        self._charts: List[Chart] = []

    @property
    def title(self) -> str:
        """Figure title (read-only)."""
        return self._title

    @property
    def charts(self) -> tuple:
        """Tuple of the charts held in this figure."""
        return tuple(self._charts)

    def add(self, chart: Chart) -> "Figure":
        """Attach a chart to the figure; returns ``self`` for chaining."""
        if not isinstance(chart, Chart):
            raise TypeError("add() expects a Chart instance")
        self._charts.append(chart)
        return self

    def remove(self, chart: Chart) -> "Figure":
        """Remove a chart from the figure; returns ``self`` for chaining."""
        self._charts.remove(chart)
        return self

    def clear(self) -> "Figure":
        """Detach every chart; returns ``self`` for chaining."""
        self._charts.clear()
        return self

    def render(self, separator: Optional[str] = None) -> str:
        """Render every chart separated by a horizontal rule.

        ``separator`` overrides the default ``=`` rule when supplied.
        """
        sep = separator if separator is not None else "=" * 56
        parts = [f"## {self._title} ##"]
        parts.extend(chart.render() for chart in self._charts)
        return ("\n" + sep + "\n").join(parts)

    def show(self) -> None:
        """Print the composed figure to standard output."""
        print(self.render())

    # ------------------------------------------------------------------
    # Dunder methods
    # ------------------------------------------------------------------
    def __len__(self) -> int:
        """Number of charts in the figure."""
        return len(self._charts)

    def __getitem__(self, index: int) -> Chart:
        """Index into the contained charts (``figure[0]``)."""
        return self._charts[index]

    def __iter__(self):
        """Iterate over the contained charts."""
        return iter(self._charts)

    def __repr__(self) -> str:
        """Developer-facing representation."""
        return f"Figure(title={self._title!r}, charts={len(self._charts)})"
