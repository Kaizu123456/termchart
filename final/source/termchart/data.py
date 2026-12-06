"""``DataSeries`` - a validated, read-only numeric data series.

Every chart in termchart consumes a ``DataSeries``.  The class demonstrates
encapsulation: the values tuple is protected (``_values``) and only exposed
through read-only properties, with validation performed in ``__init__``.
"""

from __future__ import annotations

from numbers import Real
from typing import Iterator, Sequence, Tuple


class DataSeries:
    """An immutable named sequence of real numbers.

    Parameters
    ----------
    name:
        Non-empty label for the series (shown in legends and output).
    values:
        Iterable of numeric values. Booleans are rejected because ``bool``
        subclasses ``int`` but is not a meaningful measurement here.

    Raises
    ------
    ValueError
        If the name is blank or no values are supplied.
    TypeError
        If any value is not a real number.
    """

    def __init__(self, name: str, values: Sequence[float]):
        if not isinstance(name, str) or not name.strip():
            raise ValueError("series name must be a non-empty string")

        cleaned = []
        for value in values:
            if isinstance(value, bool) or not isinstance(value, Real):
                raise TypeError(
                    f"numeric value required, got {type(value).__name__}: {value!r}"
                )
            cleaned.append(float(value))

        if not cleaned:
            raise ValueError("a DataSeries needs at least one value")

        self._name: str = name.strip()
        self._values: Tuple[float, ...] = tuple(cleaned)

    # ------------------------------------------------------------------
    # Accessors (encapsulation: callers read but cannot mutate the tuple)
    # ------------------------------------------------------------------
    @property
    def name(self) -> str:
        """The display name of the series (read-only)."""
        return self._name

    @property
    def values(self) -> Tuple[float, ...]:
        """A copy-safe tuple of the numeric values (read-only)."""
        return self._values

    # ------------------------------------------------------------------
    # Basic statistics
    # ------------------------------------------------------------------
    def minimum(self) -> float:
        """Return the smallest value in the series."""
        return min(self._values)

    def maximum(self) -> float:
        """Return the largest value in the series."""
        return max(self._values)

    def mean(self) -> float:
        """Return the arithmetic mean of the values."""
        return sum(self._values) / len(self._values)

    # ------------------------------------------------------------------
    # Dunder methods
    # ------------------------------------------------------------------
    def __len__(self) -> int:
        """Return the number of data points."""
        return len(self._values)

    def __getitem__(self, index: int) -> float:
        """Support ``series[0]`` indexing into the underlying tuple."""
        return self._values[index]

    def __iter__(self) -> Iterator[float]:
        """Iterate over the numeric values."""
        return iter(self._values)

    def __repr__(self) -> str:
        """Unambiguous developer-facing representation."""
        return f"DataSeries(name={self._name!r}, values={self._values!r})"

    def __eq__(self, other: object) -> bool:
        """Two series are equal when name and values both match."""
        if not isinstance(other, DataSeries):
            return NotImplemented
        return self._name == other._name and self._values == other._values

    def __add__(self, other: "DataSeries") -> "DataSeries":
        """Concatenate two series with ``series_a + series_b``."""
        if not isinstance(other, DataSeries):
            return NotImplemented
        return DataSeries(
            name=f"{self._name}+{other._name}",
            values=self._values + other._values,
        )
