"""Single source of truth for the package version.

Kept in its own file so both ``termchart/__init__.py`` and ``pyproject.toml``
can read the same value without importing the whole package at build time.
"""

__version__ = "0.1.0"
