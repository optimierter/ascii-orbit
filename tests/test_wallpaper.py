import unittest
from unittest.mock import patch
from types import SimpleNamespace
from wallpaper import monitors, command

class WallpaperTests(unittest.TestCase):
    @patch('wallpaper.subprocess.run')
    def test_monitors(self, run):
        run.return_value = SimpleNamespace(stdout='[{"name":"DP-1"},{"name":"HDMI-A-1","disabled":true}]')
        self.assertEqual(monitors(), [{'name':'DP-1'}])
    def test_command(self):
        args = command('HDMI-A-1')
        self.assertIn('--output-name=HDMI-A-1', args)
        self.assertIn('--layer=bottom', args)
        self.assertTrue(args[-1].endswith('ascii_orbit.py'))
