"""Shared rendering helpers for termchart chart classes.

These functions are pure (no module-level state) so they can be unit-tested
in isolation and reused by every chart subclass.
"""

from __future__ import annotations

from typing import List, Sequence, Tuple


def scale(value: float, low: float, high: float, out_low: int, out_high: int) -> int:
    """Map ``value`` from the range ``[low, high]`` onto ``[out_low, out_high]``.

    A degenerate range (``low == high``) collapses to ``out_low`` instead of
    raising a division error, which keeps rendering safe for constant data.
    """
    if high == low:
        return out_low
    ratio = (value - low) / (high - low)
    return round(out_low + ratio * (out_high - out_low))


def bin_counts(values: Sequence[float], bins: int) -> Tuple[List[float], List[int]]:
    """Split ``values`` into ``bins`` equal-width bins.

    Returns
    -------
    edges : list of float
        ``bins + 1`` bin boundaries.
    counts : list of int
        Number of values falling into each bin.
    """
    if bins < 1:
        raise ValueError("bins must be a positive integer")
    lo, hi = min(values), max(values)
    if lo == hi:
        # Constant data: one wide bin holding every value.
        return [lo, hi], [len(values)]
    width = (hi - lo) / bins
    edges = [lo + i * width for i in range(bins + 1)]
    counts = [0] * bins
    for value in values:
        index = int((value - lo) / width)
        if index == bins:  # value sits exactly on the upper edge
            index = bins - 1
        counts[index] += 1
    return edges, counts
