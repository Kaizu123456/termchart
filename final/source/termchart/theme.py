"""``Theme`` - visual style for a rendered chart (glyphs for bars, markers, axes).

Themes are small value objects: they hold protected attributes exposed
through properties and compare by value.
"""

from __future__ import annotations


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
        return f"Theme(name={self._name!r}, bar={self._bar!r}, marker={self._marker!r})"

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
