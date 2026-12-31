"""Unit tests for the pure pinch -> volume mapping (no webcam needed)."""

import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from volume_mapping import (  # noqa: E402
    clamp,
    interp,
    pinch_to_bar_y,
    pinch_to_percent,
    pinch_to_volume_level,
    smooth,
)


class TestClampAndInterp(unittest.TestCase):
    def test_clamp(self):
        self.assertEqual(clamp(5, 0, 10), 5)
        self.assertEqual(clamp(-1, 0, 10), 0)
        self.assertEqual(clamp(11, 0, 10), 10)

    def test_clamp_rejects_inverted_range(self):
        with self.assertRaises(ValueError):
            clamp(5, 10, 0)

    def test_interp_midpoint_and_ends(self):
        self.assertEqual(interp(50, 50, 300, 0, 100), 0)
        self.assertEqual(interp(175, 50, 300, 0, 100), 50)
        self.assertEqual(interp(300, 50, 300, 0, 100), 100)

    def test_interp_clamps_outside_input_range(self):
        self.assertEqual(interp(0, 50, 300, 0, 100), 0)
        self.assertEqual(interp(999, 50, 300, 0, 100), 100)

    def test_interp_inverted_output(self):
        self.assertEqual(interp(50, 50, 300, 400, 150), 400)
        self.assertEqual(interp(300, 50, 300, 400, 150), 150)

    def test_interp_rejects_empty_input_range(self):
        with self.assertRaises(ValueError):
            interp(1, 10, 10, 0, 100)


class TestPinchMapping(unittest.TestCase):
    def test_percent_endpoints_and_midpoint(self):
        self.assertEqual(pinch_to_percent(50), 0)
        self.assertEqual(pinch_to_percent(175), 50)
        self.assertEqual(pinch_to_percent(300), 100)

    def test_percent_clamps(self):
        self.assertEqual(pinch_to_percent(10), 0)
        self.assertEqual(pinch_to_percent(500), 100)

    def test_percent_custom_range(self):
        self.assertEqual(pinch_to_percent(100, min_px=100, max_px=200), 0)
        self.assertEqual(pinch_to_percent(150, min_px=100, max_px=200), 50)

    def test_volume_level_maps_onto_db_range(self):
        # Typical Windows endpoint range is like -65.25 dB .. 0 dB.
        self.assertAlmostEqual(pinch_to_volume_level(50, -65.25, 0.0), -65.25)
        self.assertAlmostEqual(pinch_to_volume_level(300, -65.25, 0.0), 0.0)
        self.assertAlmostEqual(pinch_to_volume_level(175, -60.0, 0.0), -30.0)

    def test_volume_level_rejects_inverted_range(self):
        with self.assertRaises(ValueError):
            pinch_to_volume_level(100, 0.0, -60.0)

    def test_bar_y_grows_upward(self):
        self.assertEqual(pinch_to_bar_y(50), 400)
        self.assertEqual(pinch_to_bar_y(300), 150)
        self.assertLess(pinch_to_bar_y(250), pinch_to_bar_y(100))


class TestSmooth(unittest.TestCase):
    def test_first_sample_passes_through(self):
        self.assertEqual(smooth(None, 42.0, 0.35), 42.0)

    def test_blends_toward_new_sample(self):
        self.assertAlmostEqual(smooth(100.0, 200.0, 0.5), 150.0)
        self.assertEqual(smooth(100.0, 200.0, 0.0), 100.0)
        self.assertEqual(smooth(100.0, 200.0, 1.0), 200.0)

    def test_rejects_bad_weight(self):
        with self.assertRaises(ValueError):
            smooth(1.0, 2.0, 1.5)


if __name__ == "__main__":
    unittest.main()
