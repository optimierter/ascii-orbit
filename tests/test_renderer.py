import unittest
import tempfile
from pathlib import Path
from ascii_orbit import DEFAULTS, load_config, render, starfield

class RendererTests(unittest.TestCase):
    def test_modes(self):
        for shading in (True, False):
            config = dict(DEFAULTS, shading=shading, planet_color="#FF0000")
            self.assertEqual(len(render(0, 80, 30, config).splitlines()), 30)
    def test_no_stars(self):
        self.assertEqual(len(starfield(0, 80, 30, dict(DEFAULTS, star_density=0))[0]), 0)
    def test_config(self):
        with tempfile.TemporaryDirectory() as d:
            path = Path(d)/"config.json"
            path.write_text('{"fps": 0}')
            with self.assertRaises(ValueError):
                load_config(path)
            path.write_text('{"fps": 25}')
            self.assertEqual(load_config(path)["fps"], 25)
    def test_small(self):
        render(0, 1, 1, DEFAULTS)
