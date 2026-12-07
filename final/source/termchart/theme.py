
from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import List, Optional, Sequence, Tuple

# ----------------------------------------------------------------------
# data
# ----------------------------------------------------------------------
class DataSeries:
    """An immutable, non-empty sequence of numeric values."""

    def __init__(self, values: Sequence[float]):
        vals = [float(v) for v in values]
        if not vals:
            raise ValueError("a DataSeries needs at least one value")
        self._values: Tuple[float, ...] = tuple(vals)
        
    @property
    def values(self) -> Tuple[float, ...]:
        return self._values
        
    def __len__(self) -> int:
        return len(self._values)
        
    def __iter__(self):
        return iter(self._values)
        
    def __repr__(self) -> str:
        return f"DataSeries({list(self._values)!r})"

# ----------------------------------------------------------------------
# theme
# ----------------------------------------------------------------------
@dataclass(frozen=True)
class Theme:
    """Characters used to draw charts."""

    bar: str = "#"
    marker: str = "*"
    axis: str = "-"
    corner: str = "+"

    @classmethod
    def default(cls) -> "Theme":
        return cls()

# ----------------------------------------------------------------------
# utils
# ----------------------------------------------------------------------
def scale(value: float, in_min: float, in_max: float,
          out_min: float, out_max: float) -> int:
    """Linearly map ``value`` from [in_min, in_max] to [out_min, out_max]."""
    if in_max == in_min:
        return int(out_min)
    ratio = (value - in_min) / (in_max - in_min)
    return int(round(out_min + ratio * (out_max - out_min)))

def bin_counts(values: Sequence[float], bins: int) -> Tuple[List[float], List[int]]:
    """Return (edges, counts) for ``bins`` equal-width bins."""
    lo, hi = min(values), max(values)
    if hi == lo:
        hi = lo + 1.0
    width = (hi - lo) / bins
    edges = [lo + i * width for i in range(bins + 1)]
    counts = [0] * bins
    for v in values:
        idx = min(int((v - lo) / width), bins - 1)
        counts[idx] += 1
    return edges, counts

# ----------------------------------------------------------------------
# charts
# ----------------------------------------------------------------------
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
        self._title: str = title.strip()
        self._series: DataSeries = series
        self._theme: Theme = theme if theme is not None else Theme.default()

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

    def __repr__(self) -> str:
        return f"{type(self).__name__}(title={self._title!r}, points={len(self._series)})"

    def __str__(self) -> str:
        """``str(chart)`` returns the rendered chart."""
        return self.render()

    def __lt__(self, other: object) -> bool:
        """Operator overloading: compare charts by how many points they hold."""
        if not isinstance(other, Chart):
            return NotImplemented
        return len(self._series) < len(other._series)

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
        if width < 5:
            raise ValueError("width must be at least 5 columns")
        if labels is not None and len(labels) != len(series):
            raise ValueError("labels length must match the number of values")
        self._width: int = width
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
        vmax = max(values)
        lines = [self._header()]
        for label, value in zip(self._labels, values):
            length = scale(value, 0, vmax, 0, self._width) if vmax > 0 else 0
            bar = self._theme.bar * length
            lines.append(f"{label:>10} | {bar} {value:g}")
        lines.append(f"scale: 0 -> {vmax:g} ({self._width} columns)")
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
        if width < 5 or height < 3:
            raise ValueError("width must be >= 5 and height >= 3")
        self._width: int = width
        self._height: int = height

    def render(self) -> str:
        values = list(self._series.values)
        n = len(values)
        cols, rows = self._width, self._height
        grid = [[" "] * cols for _ in range(rows)]
        vmin, vmax = min(values), max(values)
        for i, value in enumerate(values):
            col = 0 if n == 1 else scale(i, 0, n - 1, 0, cols - 1)
            row = scale(value, vmin, vmax, rows - 1, 0)
            grid[row][col] = self._theme.marker

        lines = [self._header()]
        for row in grid:
            lines.append(f"{self._theme.corner}{''.join(row)}")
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
        if bins < 1:
            raise ValueError("bins must be a positive integer")
        if width < 5:
            raise ValueError("width must be at least 5 columns")
        self._bins: int = bins
        self._width: int = width

    def render(self) -> str:
        edges, counts = bin_counts(self._series.values, self._bins)
        cmax = max(counts) if counts else 0
        lines = [self._header()]
        for index, count in enumerate(counts):
            lo, hi = edges[index], edges[index + 1]
            length = scale(count, 0, cmax, 0, self._width) if cmax > 0 else 0
            lines.append(
                f"[{lo:7.2f},{hi:7.2f}) | {self._theme.bar * length} {count}"
            )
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
        self._width: int = width
        self._height: int = height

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
        grid = [[" "] * cols for _ in range(rows)]
        xs, ys = self._x.values, self._y.values
        xmin, xmax = min(xs), max(xs)
        ymin, ymax = min(ys), max(ys)
        for xv, yv in zip(xs, ys):
            col = 0 if xmax == xmin else scale(xv, xmin, xmax, 0, cols - 1)
            row = 0 if ymax == ymin else scale(yv, ymin, ymax, rows - 1, 0)
            grid[row][col] = self._theme.marker

        lines = [self._header()]
        for row in grid:
            lines.append(f"{self._theme.corner}{''.join(row)}")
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

    def render(self) -> str:
        """Render every chart separated by a horizontal rule."""
        separator = "=" * 56
        parts = [f"## {self._title} ##"]
        parts.extend(chart.render() for chart in self._charts)
        return ("\n" + separator + "\n").join(parts)

    def show(self) -> None:
        """Print the composed figure to standard output."""
        print(self.render())

    def __len__(self) -> int:
        return len(self._charts)

    def __iter__(self):
        return iter(self._charts)

    def __repr__(self) -> str:
        return f"Figure(title={self._title!r}, charts={len(self._charts)})"

# ----------------------------------------------------------------------
# demo
# ----------------------------------------------------------------------
if __name__ == "__main__":
    data = DataSeries([3, 7, 5, 9, 4, 8, 6])
    fig = (
        Figure("Demo")
        .add(BarChart("Bars", data, labels=list("ABCDEFG")))
        .add(LineChart("Line", data))
        .add(Histogram("Histogram", data, bins=4))
        .add(ScatterChart("Scatter", data, DataSeries([1, 2, 3, 4, 5, 6, 7])))
    )
    fig.show()
