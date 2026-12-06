"""Unit tests for ``termchart.theme`` (Theme presets and equality)."""

import unittest

from termchart import Theme


class TestTheme(unittest.TestCase):
    def test_preset_default(self):
        theme = Theme.default()
        self.assertEqual(theme.name, "default")
        self.assertEqual(theme.bar, "█")

    def test_preset_minimal_is_ascii(self):
        theme = Theme.minimal()
        self.assertEqual(theme.marker, "*")
        self.assertEqual(theme.bar, "#")

    def test_preset_neon(self):
        theme = Theme.neon()
        self.assertEqual(theme.marker, "◆")

    def test_equality(self):
        self.assertEqual(Theme("default"), Theme.default())
        self.assertNotEqual(Theme("default"), Theme("minimal"))

    def test_repr(self):
        self.assertIn("default", repr(Theme.default()))

    def test_rejects_blank_name(self):
        with self.assertRaises(ValueError):
            Theme("")


if __name__ == "__main__":
    unittest.main()
