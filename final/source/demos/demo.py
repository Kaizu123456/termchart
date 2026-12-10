"""Runnable demonstration for termchart.

Usage (works from any working directory, including VS Code Code Runner):
    python demos/demo.py
"""

import sys
from pathlib import Path

# Ensure the project root (the folder that holds the ``termchart`` package)
# is importable even when this file is launched directly without PYTHONPATH.
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from termchart import (
    BarChart,
    DataSeries,
    Figure,
    Histogram,
    LineChart,
    ScatterChart,
    Theme,
)


def main() -> None:
    # 1. Bar chart - weekly temperature readings with day labels
    temps = DataSeries("weekly temps", [22, 25, 21, 30, 28, 26, 24])
    days = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]
    bars = BarChart(
        "Weekly Temperature (C)",
        temps,
        labels=days,
        theme=Theme.default(),
        width=36,
    )

    # 2. Line chart - same trend in a different renderer (polymorphism)
    line = LineChart("Temperature Trend", temps, theme=Theme.neon(), height=8)

    # 3. Histogram - survey age distribution, binned automatically
    ages = DataSeries(
        "survey ages",
        [18, 19, 21, 22, 23, 25, 27, 30, 32, 35, 41, 46, 52, 58, 24, 29, 33, 38],
    )
    hist = Histogram("Age Distribution", ages, bins=6, width=30)

    # 4. Scatter chart - study hours against test score
    hours = DataSeries("study hours", [1, 2, 3, 4, 5, 6, 7, 8])
    scores = DataSeries("test score", [55, 60, 58, 70, 74, 78, 82, 90])
    scatter = ScatterChart(
        "Study Hours vs Test Score",
        hours,
        scores,
        theme=Theme.minimal(),
        width=36,
        height=9,
    )

    # 5. Figure composes all charts into one printable dashboard
    dashboard = Figure("Student Performance Dashboard")
    dashboard.add(bars).add(line).add(hist).add(scatter)
    dashboard.show()


if __name__ == "__main__":
    main()
