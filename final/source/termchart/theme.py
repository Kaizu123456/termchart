``


from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Sequence


# ======================================================================
# Theme
# ======================================================================
class Theme:
    """A collection of characters used when a chart is rendered.

    Parameters
    ----------
    name:
        Human-readable theme label.
    bar:
        Character used to fill horizontal bars and histogram bins.
    marker:
        Character used for points in line and scatter charts.
    axis:
        Character used for axis lines.
    corner:
        Character used for frame corners.
    """

    def __init__(
        self,
        name: str,
        bar: str = "█",
        marker: str = "●",
        axis: str = "─",
        corner: str = "+",
    ):
        if not isinstance(name, str) or not name.strip():
            raise ValueError("theme name must be a non-empty string")
        self._name: str = name.strip()
        self._bar: str = bar
        self._marker: str = marker
        self._axis: str = axis
        self._corner: str = corner

    @property
    def name(self) -> str:
        """Theme label."""
        return self._name

    @property
    def bar(self) -> str:
        """Bar fill character."""
        return self._bar

    @property
    def marker(self) -> str:
        """Data-point marker character."""
        return self._marker

    @property
    def axis(self) -> str:
        """Axis line character."""
        return self._axis

    @property
    def corner(self) -> str:
        """Frame corner character."""
        return self._corner

    def __repr__(self) -> str:
        """Developer-facing representation of the theme."""
        return (
            f"Theme(name={self._name!r}, bar={self._bar!r}, "
            f"marker={self._marker!r}, axis={self._axis!r}, corner={self._corner!r})"
        )

    def __eq__(self, other: object) -> bool:
        """Themes are equal when every glyph and the name match."""
        if not isinstance(other, Theme):
            return NotImplemented
        return (
            self._name == other._name
            and self._bar == other._bar
            and self._marker == other._marker
            and self._axis == other._axis
            and self._corner == other._corner
        )

    def __hash__(self) -> int:
        """Hash derived from every attribute (equal themes hash equally)."""
        return hash((self._name, self._bar, self._marker, self._axis, self._corner))

    # ------------------------------------------------------------------
    # Presets
    # ------------------------------------------------------------------
    @classmethod
    def default(cls) -> "Theme":
        """Unicode block theme (best on modern terminals)."""
        return cls("default")

    @classmethod
    def minimal(cls) -> "Theme":
        """ASCII-only theme using ``#`` and ``*`` (safe on old terminals)."""
        return cls("minimal", bar="#", marker="*", axis="-", corner="+")

    @classmethod
    def neon(cls) -> "Theme":
        """Heavy block theme using box-drawing characters."""
        return cls("neon", bar="▓", marker="◆", axis="═", corner="╔")


# ======================================================================
# Abstract base class
# ======================================================================
class Chart(ABC):
    """Abstract base class for every terminal-rendered chart.

    Holds the options shared by all chart types: an optional title, a
    rendering :class:`Theme`, and the plot width in characters.

    Parameters
    ----------
    title:
        Optional title printed above the chart.
    theme:
        Glyph set used when rendering; defaults to ``Theme.default()``.
    width:
        Plot area width in characters.
    """

    def __init__(
        self,
        title: str | None = None,
        theme: Theme | None = None,
        width: int = 40,
    ) -> None:
        if not isinstance(width, int) or width <= 0:
            raise ValueError("width must be a positive integer")
        self._title: str | None = title
        self._theme: Theme = theme if theme is not None else Theme.default()
        self._width: int = width

    @property
    def title(self) -> str | None:
        """Chart title."""
        return self._title

    @property
    def theme(self) -> Theme:
        """Rendering theme."""
        return self._theme

    @property
    def width(self) -> int:
        """Plot area width in characters."""
        return self._width

    @abstractmethod
    def render(self) -> str:
        """Return the fully rendered chart as a multi-line string."""
        ...

    def __str__(self) -> str:
        """Render the chart on conversion to string."""
        return self.render()

    # ------------------------------------------------------------------
    # Shared helpers
    # ------------------------------------------------------------------
    def _render_header(self) -> list[str]:
        """Title line plus an axis underline, when a title is set."""
        lines: list[str] = []
        if self._title:
            lines.append(self._title)
            lines.append(self._theme.axis * len(self._title))
        return lines


# ======================================================================
# Concrete chart types
# ======================================================================
class BarChart(Chart):
    """Horizontal bar chart: one horizontal bar per measured value.

    Parameters
    ----------
    labels:
        Name shown beside each bar.
    values:
        Measured numeric values; bar length scales to the largest value.
    title, theme, width:
        Shared chart options (see :class:`Chart`).
    show_values:
        Whether the raw value is printed after each bar.
    """

    def __init__(
        self,
        labels: Sequence[object],
        values: Sequence[float],
        *,
        title: str | None = None,
        theme: Theme | None = None,
        width: int = 40,
        show_values: bool = True,
    ) -> None:
        labels = list(labels)
        values = list(values)
        if len(labels) != len(values):
            raise ValueError("labels and values must have the same length")
        if not values:
            raise ValueError("at least one data point is required")
        if any(not isinstance(v, (int, float)) for v in values):
            raise TypeError("all values must be numeric")
        self._labels: list[str] = [str(label) for label in labels]
        self._values: list[float] = [float(v) for v in values]
        self._show_values: bool = show_values
        super().__init__(title=title, theme=theme, width=width)

    def render(self) -> str:
        """Render the bar chart and return it as a string."""
        lines = self._render_header()
        max_value = max(abs(v) for v in self._values)
        label_width = max(len(label) for label in self._labels)

        for label, value in zip(self._labels, self._values):
            if max_value > 0:
                bar_length = int(round(abs(value) / max_value * self._width))
            else:
                bar_length = 0
            bar = self._theme.bar * bar_length
            suffix = f" {value:g}" if self._show_values else ""
            lines.append(
                f"{label.rjust(label_width)} {self._theme.axis} {bar}{suffix}"
            )
        return "\n".join(lines)


class LineChart(Chart):
    """Line chart: values plotted sequentially against their index.

    Parameters
    ----------
    values:
        Numeric series; position on the x axis follows list order.
    height:
        Plot area height in rows.
    title, theme, width:
        Shared chart options (see :class:`Chart`).
    """

    def __init__(
        self,
        values: Sequence[float],
        *,
        title: str | None = None,
        theme: Theme | None = None,
        width: int = 40,
        height: int = 10,
    ) -> None:
        values = list(values)
        if not values:
            raise ValueError("at least one data point is required")
        if any(not isinstance(v, (int, float)) for v in values):
            raise TypeError("all values must be numeric")
        if not isinstance(height, int) or height <= 0:
            raise ValueError("height must be a positive integer")
        self._values: list[float] = [float(v) for v in values]
        self._height: int = height
        super().__init__(title=title, theme=theme, width=width)

    @property
    def height(self) -> int:
        """Plot area height in rows."""
        return self._height

    def render(self) -> str:
        """Render the line chart and return it as a string."""
        lines = self._render_header()

        vmin, vmax = min(self._values), max(self._values)
        vrange = vmax - vmin
        if vrange == 0:
            vrange = 1.0
        n = len(self._values)

        grid = [[" "] * self._width for _ in range(self._height)]
        for i, value in enumerate(self._values):
            col = round(i * (self._width - 1) / max(n - 1, 1))
            row = round((vmax - value) / vrange * (self._height - 1))
            grid[row][col] = self._theme.marker

        label_w = 8
        for row_index, row_cells in enumerate(grid):
            if row_index == 0:
                side_label = f"{vmax:>{label_w}.2f}"
            elif row_index == self._height - 1:
                side_label = f"{vmin:>{label_w}.2f}"
            else:
                side_label = " " * label_w
            lines.append(f"{side_label} {self._theme.axis}{''.join(row_cells)}")

        lines.append(
            " " * (label_w + 1)
            + self._theme.corner
            + self._theme.axis * self._width
            + self._theme.corner
        )
        return "\n".join(lines)


class Histogram(Chart):
    """Histogram: raw data grouped into equal-width frequency bins.

    Parameters
    ----------
    data:
        Raw numeric observations.
    bins:
        Number of bins the data range is split into.
    value_range:
        Optional ``(low, high)`` tuple overriding the data-derived range.
    title, theme, width:
        Shared chart options (see :class:`Chart`).
    """

    def __init__(
        self,
        data: Sequence[float],
        bins: int = 10,
        *,
        value_range: tuple[float, float] | None = None,
        title: str | None = None,
        theme: Theme | None = None,
        width: int = 40,
    ) -> None:
        data = list(data)
        if not data:
            raise ValueError("data cannot be empty")
        if any(not isinstance(v, (int, float)) for v in data):
            raise TypeError("all data values must be numeric")
        if not isinstance(bins, int) or bins <= 0:
            raise ValueError("bins must be a positive integer")
        if value_range is not None:
            low, high = value_range
            if high <= low:
                raise ValueError("value_range high must be greater than low")
        self._data: list[float] = [float(v) for v in data]
        self._bins: int = bins
        self._value_range: tuple[float, float] | None = value_range
        super().__init__(title=title, theme=theme, width=width)

    @property
    def bins(self) -> int:
        """Number of bins."""
        return self._bins

    def render(self) -> str:
        """Render the histogram and return it as a string."""
        lines = self._render_header()

        if self._value_range is not None:
            low, high = self._value_range
        else:
            low, high = min(self._data), max(self._data)
        if high == low:
            high = low + 1.0

        edges = [low + (high - low) * i / self._bins for i in range(self._bins + 1)]
        counts = [0] * self._bins
        for value in self._data:
            index = int((value - low) / (high - low) * self._bins)
            index = min(max(index, 0), self._bins - 1)
            counts[index] += 1

        max_count = max(counts) or 1
        labels = [f"[{edges[i]:.2f}, {edges[i + 1]:.2f})" for i in range(self._bins)]
        label_width = max(len(label) for label in labels)

        for i in range(self._bins):
            bar_length = int(round(counts[i] / max_count * self._width))
            bar = self._theme.bar * bar_length
            lines.append(
                f"{labels[i].ljust(label_width)} {self._theme.axis} "
                f"{bar} ({counts[i]})"
            )
        return "\n".join(lines)


class ScatterChart(Chart):
    """Scatter chart: an x/y point cloud of paired observations.

    Parameters
    ----------
    x_values:
        Values on the horizontal axis.
    y_values:
        Values on the vertical axis; paired by position with ``x_values``.
    height:
        Plot area height in rows.
    title, theme, width:
        Shared chart options (see :class:`Chart`).
    """

    def __init__(
        self,
        x_values: Sequence[float],
        y_values: Sequence[float],
        *,
        title: str | None = None,
        theme: Theme | None = None,
        width: int = 40,
        height: int = 10,
    ) -> None:
        x_values = list(x_values)
        y_values = list(y_values)
        if len(x_values) != len(y_values):
            raise ValueError("x_values and y_values must have the same length")
        if not x_values:
            raise ValueError("at least one data point is required")
        if any(not isinstance(v, (int, float)) for v in x_values + y_values):
            raise TypeError("all values must be numeric")
        if not isinstance(height, int) or height <= 0:
            raise ValueError("height must be a positive integer")
        self._x_values: list[float] = [float(v) for v in x_values]
        self._y_values: list[float] = [float(v) for v in y_values]
        self._height: int = height
        super().__init__(title=title, theme=theme, width=width)

    @property
    def height(self) -> int:
        """Plot area height in rows."""
        return self._height

    def render(self) -> str:
        """Render the scatter chart and return it as a string."""
        lines = self._render_header()

        xmin, xmax = min(self._x_values), max(self._x_values)
        ymin, ymax = min(self._y_values), max(self._y_values)
        xrange = xmax - xmin or 1.0
        yrange = ymax - ymin or 1.0

        grid = [[" "] * self._width for _ in range(self._height)]
        for x, y in zip(self._x_values, self._y_values):
            col = round((x - xmin) / xrange * (self._width - 1))
            row = round((ymax - y) / yrange * (self._height - 1))
            grid[row][col] = self._theme.marker

        label_w = 8
        for row_index, row_cells in enumerate(grid):
            if row_index == 0:
                side_label = f"{ymax:>{label_w}.2f}"
            elif row_index == self._height - 1:
                side_label = f"{ymin:>{label_w}.2f}"
            else:
                side_label = " " * label_w
            lines.append(f"{side_label} {self._theme.axis}{''.join(row_cells)}")

        lines.append(
            " " * (label_w + 1)
            + self._theme.corner
            + self._theme.axis * self._width
            + self._theme.corner
        )
        lines.append(
            f"{f'{xmin:.2f}':>{label_w}} {f'{xmax:.2f}':>{self._width + 4}}"
        )
        return "\n".join(lines)


# ======================================================================
# Demo
# ======================================================================
if __name__ == "__main__":
    print("=== THEMES ===")
    print(Theme.default())
    print(Theme.minimal())
    print(Theme.neon())
    print("default == minimal:", Theme.default() == Theme.minimal())
    print()

    print("=== BarChart ===")
    print(
        BarChart(
            ["Alpha", "Beta", "Gamma", "Delta"],
            [15, 30, 22, 45],
            title="Sample Bar Chart",
            theme=Theme.neon(),
            width=28,
        )
    )
    print()

    print("=== LineChart ===")
    print(
        LineChart(
            [10, 25, 18, 32, 28, 40, 35],
            title="Sample Line Chart",
            width=28,
            height=7,
        )
    )
    print()

    print("=== Histogram ===")
    print(
        Histogram(
            [1.2, 1.5, 1.5, 2.1, 2.3, 2.7, 3.0, 3.1, 3.4, 3.5, 3.9, 4.2],
            bins=4,
            title="Sample Histogram",
            theme=Theme.minimal(),
            width=28,
        )
    )
    print()

    print("=== ScatterChart ===")
    print(
        ScatterChart(
            [1, 2, 3, 4, 5, 6, 7],
            [2, 4, 5, 7, 6, 9, 8],
            title="Sample Scatter Chart",
            width=28,
            height=7,
        )
    )
