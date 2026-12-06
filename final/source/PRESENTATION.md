# termchart — 5–7 Minute Presentation Script

Phase 5 deliverable: a timed talk plus a live console demo. Total target:
**6 minutes**. Commands assume the project root (`termchart/`).

## Before you start (setup checklist)

- [ ] `python -m unittest discover -s tests -v` → `OK` (31 tests)
- [ ] `PYTHONPATH=. python demos/demo.py` renders the dashboard
- [ ] Terminal font supports Unicode blocks (`█ ▓ ● ◆`); fall back to
      `Theme.minimal()` (`#` / `*`) if glyphs look broken
- [ ] GitHub repo pushed; `pip install .` verified locally

## Timed outline

| Time | Segment | What to say / show |
|---|---|---|
| 0:00–0:40 | **Hook & problem** | "Most charting libraries open a GUI or pull in heavy dependencies. `termchart` visualizes data in the terminal itself — fast, scriptable, and dependency-free." Show the demo dashboard running. |
| 0:40–1:40 | **Idea & features (Phase 1)** | Five features: bar, line, histogram, scatter, composed figures. Show the UML (`docs/uml.puml`) and the OOP coverage table in the README. |
| 1:40–2:40 | **OOP design (Phase 2)** | Walk the hierarchy: abstract `Chart` base; four subclasses; `DataSeries` and `Theme` composed into charts; `Figure` composing charts. Point out protected attributes + `@property` accessors (encapsulation). |
| 2:40–3:40 | **Polymorphism & dunders** | Show `render()` overridden in each subclass — one interface, four outputs. Demonstrate operators live: `a + b` on `DataSeries`, `chart_a < chart_b` via `__lt__`, `__repr__` / `__eq__`. |
| 3:40–4:50 | **Live demo (Phase 3)** | Run `PYTHONPATH=. python demos/demo.py`. Then open `demos/demo.py` and swap `Theme.default()` for `Theme.minimal()` / `Theme.neon()` to show styling. Run the test suite: `python -m unittest discover -s tests -v` → 31 tests OK. |
| 4:50–5:40 | **Packaging (Phases 4–5)** | Show `README.md`, `pyproject.toml`, `LICENSE`, version in `termchart/__version__.py`. Verify install: `pip install .` then `python -c "import termchart; print(termchart.__version__)"`. Explain the PyPI upload steps (`python -m build`, `twine upload dist/*`). |
| 5:40–6:00 | **Roadmap & Q&A** | Roadmap: CSV loader, stacked bars, PNG export. Invite questions. |

## Live one-liners to type during the demo

```bash
# 1. Tests green
python -m unittest discover -s tests -v

# 2. Full dashboard
PYTHONPATH=. python demos/demo.py

# 3. Installability check
pip install .
python -c "import termchart; print(termchart.__version__)"
```

```python
# 4. Interactive OOP walkthrough (python REPL)
from termchart import DataSeries, BarChart, LineChart

a = DataSeries("q1", [10, 20, 30])
b = DataSeries("q2", [40, 50])
print(a + b)          # __add__
print(a == DataSeries("q1", [10, 20, 30]))   # __eq__

bar = BarChart("bar", a)
line = LineChart("line", a)
print(bar < line)     # __lt__: compares point counts
for chart in (bar, line):   # polymorphism: same render() call
    print(chart.render()[:60])
```

## Anticipated Q&A

- **Why no external plotting library?** Zero runtime dependencies means
  `pip install termchart` works anywhere, including minimal servers and
  containers without a display.
- **Where is encapsulation?** Attributes are `_protected` and exposed via
  read-only `@property`; invalid input raises `ValueError`/`TypeError` in
  the constructor.
- **Where is polymorphism?** Every chart overrides `render()`; a loop over
  mixed chart types calls the correct renderer automatically.
- **How would you publish to PyPI?** `python -m build` then
  `twine upload dist/*`; metadata already lives in `pyproject.toml`.
