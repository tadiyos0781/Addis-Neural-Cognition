import unittest
from unittest.mock import MagicMock, patch
import sys
import os

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from heart.hormonal_system import HormonalSystem

class TestHormonalSystem(unittest.TestCase):

    def setUp(self):
        self.hormonal_system = HormonalSystem()

    def test_initial_hormone_levels(self):
        """Test that hormones are initialized with baseline levels."""
        initial_levels = self.hormonal_system.levels
        self.assertIn("cortisol", initial_levels)
        self.assertIn("dopamine", initial_levels)
        self.assertIn("oxytocin", initial_levels)
        self.assertIn("serotonin", initial_levels)
        self.assertIn("adrenaline", initial_levels)
        self.assertEqual(initial_levels["cortisol"], 0.1)
        self.assertEqual(initial_levels["dopamine"], 0.4)
        self.assertEqual(initial_levels["oxytocin"], 0.0)
        self.assertEqual(initial_levels["serotonin"], 0.5)
        self.assertEqual(initial_levels["adrenaline"], 0.0)

    def test_release_hormone(self):
        """Test increasing a hormone level within bounds."""
        self.hormonal_system.release("dopamine", 0.2)
        self.assertAlmostEqual(self.hormonal_system.levels["dopamine"], 0.6)

        self.hormonal_system.release("cortisol", 0.9)
        self.assertAlmostEqual(self.hormonal_system.levels["cortisol"], 1.0) # Should cap at 1.0

    def test_release_unknown_hormone(self):
        """Test attempting to release an unknown hormone."""
        with self.assertLogs('heart.hormonal_system', level='WARNING') as cm:
            self.hormonal_system.release("unknown_hormone", 0.5)
            self.assertIn("Attempted to release unknown hormone: unknown_hormone", cm.output[0])

    def test_update_decay_hormone_levels(self):
        """Test that hormones decay towards their baseline."""
        # Set some levels to test decay
        self.hormonal_system.levels["cortisol"] = 0.5
        self.hormonal_system.levels["dopamine"] = 0.8
        self.hormonal_system.levels["oxytocin"] = 0.3

        self.hormonal_system.update()

        # Verify decay (exact values depend on decay rates)
        # cortisol: 0.5 * (1 - 0.02) = 0.49 (but capped at baseline 0.1)
        self.assertAlmostEqual(self.hormonal_system.levels["cortisol"], 0.49)
        # dopamine: 0.8 * (1 - 0.05) = 0.76 (but capped at baseline 0.4)
        self.assertAlmostEqual(self.hormonal_system.levels["dopamine"], 0.76)
        # oxytocin: 0.3 * (1 - 0.03) = 0.291 (but capped at baseline 0.0)
        self.assertAlmostEqual(self.hormonal_system.levels["oxytocin"], 0.291)

    def test_update_hormone_levels_at_baseline(self):
        """Test that hormones at or below baseline don't decay further than baseline."""
        self.hormonal_system.levels["cortisol"] = 0.1 # At baseline
        self.hormonal_system.levels["oxytocin"] = 0.0 # At baseline

        self.hormonal_system.update()

        self.assertAlmostEqual(self.hormonal_system.levels["cortisol"], 0.1)
        self.assertAlmostEqual(self.hormonal_system.levels["oxytocin"], 0.0)

if __name__ == '__main__':
    unittest.main()


