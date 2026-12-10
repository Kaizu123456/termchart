# termchart

**Zero-dependency ASCII / terminal visualization library for Python.**

`termchart` turns numeric data into charts that render directly in the
console  horizontal bar charts, line charts, frequency histograms, and
two-dimensional scatter plots  with no GUI, no Matplotlib, and no
third-party runtime dependency. It was designed as an object-oriented
programming (OOP) showcase project: every rubric requirement (classes,
encapsulation, inheritance, polymorphism, dunder methods, composition)
maps to a deliberate design decision.

- **Category:** Visualization
- **Version:** `0.1.0` (see `termchart/__version__.py`)
- **Python:** ≥ 3.8
- **Runtime dependencies:** none (standard library only)

---

## Table of Contents

1. [Features](#features)
2. [Installation](#installation)
3. [Quick Start](#quick-start)
4. [Usage Examples](#usage-examples)
5. [API Reference](#api-reference)
6. [OOP Requirements Coverage](#oop-requirements-coverage)
7. [Class Design (UML)](#class-design-uml)
8. [Project Structure](#project-structure)
9. [Testing](#testing)
10. [Roadmap](#roadmap)
11. [Contributors](#contributors)
12. [License](#license)

---

## Features

1. **Bar charts** — horizontal bars with custom category labels and scaling.
2. **Line charts** — values plotted against their index on an ASCII grid.
3. **Histograms** — automatic equal-width binning of raw numeric data.
4. **Scatter plots** — x/y point clouds rendered on a character grid.
5. **Composed figures** — a `Figure` container that renders many charts
   together as one dashboard, plus switchable visual `Theme` presets.

All charts share one polymorphic interface: `chart.render()` returns a
string and `chart.show()` prints it.

## Installation

### Option A — install from source (development)

```bash
cd termchart
pip install -e .
```

### Option B — run without installing

```bash
PYTHONPATH=. python demos/demo.py
```

### Option C — from PyPI (after publishing, Phase 5)

```bash
pip install termchart
python -c "import termchart; print(termchart.__version__)"
```

## Quick Start

```python
from termchart import DataSeries, BarChart, Theme

# 1. Wrap raw numbers in a validated, read-only DataSeries
temps = DataSeries("weekly temps", [22, 25, 21, 30, 28, 26, 24])

# 2. Build a chart; DataSeries and Theme are composed into the chart
chart = BarChart(
    "Weekly Temperature (°C)",
    temps,
    labels=["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"],
    theme=Theme.default(),
    width=36,
)

# 3. render() -> str, show() -> print
chart.show()
```

Output (excerpt):

```Horizontal bar chart
========================================================
Weekly Temperature (C)
──────────────────────────
       Mon | ██████████████████████████ 22
       Tue | ██████████████████████████████ 25
       Wed | █████████████████████████ 21
       Thu | ████████████████████████████████████ 30
       Fri | ██████████████████████████████████ 28
       Sat | ███████████████████████████████ 26
       Sun | █████████████████████████████ 24
scale: 0 -> 30 (36 columns)
========================================================
```

## Usage Examples

### Line chart (polymorphic renderer)

```python
from termchart import DataSeries, LineChart, Theme

temps = DataSeries("weekly temps", [22, 25, 21, 30, 28, 26, 24])
LineChart("Temperature Trend", temps, theme=Theme.neon(), height=8).show()
```

```ASCII line chart
========================================================
Temperature Trend
═════════════════════
╔                    ◆                   
╔                                        
╔                          ◆             
╔                                ◆       
╔      ◆                                 
╔                                       ◆
╔◆                                       
╔             ◆                          
╔════════════════════════════════════════
y: 21 .. 30 | x: 1 .. 7
========================================================
```


### Histogram (automatic binning)

```python
from termchart import DataSeries, Histogram

ages = DataSeries("survey ages",
                  [18, 19, 21, 22, 23, 25, 27, 30, 32, 35, 41, 46, 52, 58])
Histogram("Age Distribution", ages, bins=6, width=30).show()
```

```Frequency histogram
========================================================
Age Distribution
────────────────────
[  18.00,  24.67) | ██████████████████████████████  6 ( 33%)
[  24.67,  31.33) | ████████████████████  4 ( 22%)
[  31.33,  38.00) | ███████████████  3 ( 17%)
[  38.00,  44.67) | ██████████  2 ( 11%)
[  44.67,  51.33) | █████  1 (  6%)
[  51.33,  58.00) | ██████████  2 ( 11%)
total: 18 values in 6 bins
========================================================
```
### Scatter plot (two composed series)

```python
from termchart import DataSeries, ScatterChart, Theme

hours  = DataSeries("study hours", [1, 2, 3, 4, 5, 6, 7, 8])
scores = DataSeries("test score",  [55, 60, 58, 70, 74, 78, 82, 90])
ScatterChart("Study Hours vs Test Score", hours, scores,
             theme=Theme.minimal()).show()
```

```Two-dimensional ASCII scatter plot: x-series versus y-series.
========================================================
Study Hours vs Test Score
-----------------------------
+                                   *
+                                    
+                              *     
+                         *          
+                    *               
+               *                    
+                                    
+     *    *                         
+*                                   
+------------------------------------
x: 1..8  y: 55..90  points: 8
========================================================
```

### Composed figure dashboard

```python
from termchart import DataSeries, BarChart, LineChart, Figure

temps = DataSeries("weekly temps", [22, 25, 21, 30, 28, 26, 24])
dashboard = Figure("Student Performance Dashboard")
dashboard.add(BarChart("Temps", temps, labels=["Mon","Tue","Wed","Thu","Fri","Sat","Sun"]))
dashboard.add(LineChart("Trend", temps))
dashboard.show()
```

### DataSeries operators and statistics

```python
a = DataSeries("q1", [10, 20, 30])
b = DataSeries("q2", [40, 50])

combined = a + b          # __add__ -> new DataSeries("q1+q2", [...])
len(a)                    # __len__ -> 3
a[1]                      # __getitem__ -> 20.0
a == DataSeries("q1", [10, 20, 30])   # __eq__ -> True
a.mean()                  # 20.0
```

## API Reference

| Class | Role | Key members |
|---|---|---|
| `DataSeries` | Validated numeric value object | `name`, `values`, `minimum()`, `maximum()`, `mean()`, `__len__`, `__eq__`, `__add__`, `__getitem__` |
| `Theme` | Rendering style (glyphs) | `default()`, `minimal()`, `neon()`, properties `bar` / `marker` / `axis` |
| `Chart` *(ABC)* | Abstract base for all charts | `render()`, `show()`, `title`, `series`, `theme`, `__lt__` |
| `BarChart` | Horizontal bars | `labels`, `render()` |
| `LineChart` | Index-vs-value line plot | `render()` |
| `Histogram` | Binned frequency bars | `render()` |
| `ScatterChart` | Two-series point cloud | `x`, `y`, `render()` |
| `Figure` | Composition container | `add()`, `render()`, `show()`, `__len__`, `__iter__` |

Every class and method carries a docstring (see source files); run
`pdoc termchart` (optional) to generate auto-documented HTML.

## OOP Requirements Coverage

| Rubric requirement | Implementation in `termchart` |
|---|---|
| Minimum of three core classes | `DataSeries`, `Chart`, `BarChart`, `LineChart`, `Histogram`, `ScatterChart`, `Figure`, `Theme` (8 classes) |
| Encapsulation: private/protected attributes with accessors | `_name`, `_values`, `_title`, `_series`, `_theme`, `_charts` are protected; exposed through `@property` getters; constructor validates inputs |
| Inheritance: at least one parent-child relationship | `Chart` (ABC) → `BarChart`, `LineChart`, `Histogram`, `ScatterChart` |
| Polymorphism: method overriding or operator overloading | Each subclass overrides `render()`; `Chart.__lt__` overloads the `<` operator; `DataSeries.__add__` overloads `+` |
| Dunder methods: at least three | `__repr__`, `__eq__`, `__len__`, `__add__`, `__getitem__`, `__str__`, `__lt__`, `__iter__` |
| Composition: at least one class that uses/contains another | `Chart` contains a `DataSeries` and a `Theme`; `Figure` contains a list of `Chart` objects |

## Class Design (UML)

Full PlantUML source: [`docs/uml.puml`](docs/uml.puml). Simplified view:

```mermaid
classDiagram
    class Chart {
        #_title : str
        #_series : DataSeries
        #_theme : Theme
        +render()* str
        +show() void
        +__lt__(other)
    }
    class BarChart { +render() str }
    class LineChart { +render() str }
    class Histogram { +render() str }
    class ScatterChart { +render() str }
    class DataSeries {
        -_name : str
        -_values : tuple
        +minimum() float
        +maximum() float
        +mean() float
        +__eq__(other)
        +__add__(other)
    }
    class Theme {
        -_bar : str
        -_marker : str
        +default() Theme
        +minimal() Theme
    }
    class Figure {
        -_charts : list
        +add(chart) Figure
        +render() str
    }
    Chart <|-- BarChart
    Chart <|-- LineChart
    Chart <|-- Histogram
    Chart <|-- ScatterChart
    Chart o-- DataSeries
    Chart --> Theme
    Figure o-- Chart
```

## Project Structure

```text
termchart/
├── termchart/                # installable package
│   ├── __init__.py           # public API + re-exports
│   ├── __version__.py        # single source of version "0.1.0"
│   ├── data.py               # DataSeries (encapsulation, dunders)
│   ├── theme.py              # Theme presets
│   ├── charts.py             # Chart ABC + 4 subclasses + Figure
│   └── utils.py              # scale() and bin_counts() helpers
├── demos/
│   └── demo.py               # runnable end-to-end demonstration
├── tests/
│   ├── test_data.py
│   ├── test_theme.py
│   └── test_charts.py
├── docs/
│   └── uml.puml              # PlantUML class diagram
├── pyproject.toml            # packaging / PyPI metadata
├── requirements.txt          # no runtime deps; optional pytest
├── LICENSE                   # MIT
├── README.md
└── PRESENTATION.md           # 5–7 minute demo script (Phase 5)
```

## Testing

The project ships with a standard-library `unittest` suite (31 tests)
covering validation, equality, operators, rendering output, inheritance,
and composition:

```bash
python -m unittest discover -s tests -v
```

Expected result: `Ran 31 tests ... OK`.

## Roadmap

- Stacked and grouped bar charts
- CSV / JSON data loader (`DataSeries.from_csv(...)`)
- Horizontal line-chart axis labels
- Optional PNG export via Pillow (kept out of the zero-dependency core)
- Auto-generated HTML docs with `pdoc` or Sphinx

## Contributors

| Role | Name | Responsibilities |
|---|---|---|
| Project lead / architecture |       | Class design, UML, packaging |
| Core OOP developer |       | `data.py`, `charts.py`, inheritance hierarchy |
| Features & tests developer |       | Renderers, `tests/`, `demos/demo.py` |
| Documentation & release manager |       | `README.md`, `pyproject.toml`, PyPI publish, slides |

## License

Released under the MIT License — see [LICENSE](LICENSE).
