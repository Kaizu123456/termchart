"""termchart - zero-dependency ASCII / terminal visualization library.

Public API
----------
- DataSeries : validated numeric series consumed by every chart.
- Theme      : visual style (bar glyph, marker, axis characters).
- Chart      : abstract base class for all chart types.
- BarChart, LineChart, Histogram, ScatterChart : concrete chart types.
- Figure     : composition container that renders several charts together.
"""

from .__version__ import __version__
from .data import DataSeries
from .theme import Theme
from .charts import Chart, BarChart, LineChart, Histogram, ScatterChart, Figure

__all__ = [
    "__version__",
    "DataSeries",
    "Theme",
    "Chart",
    "BarChart",
    "LineChart",
    "Histogram",
    "ScatterChart",
    "Figure",
]
