import unittest
import sys
import os

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from heart.virtual_physiology import VirtualPhysiology

class TestVirtualPhysiology(unittest.TestCase):

    def setUp(self):
        self.vp = VirtualPhysiology()

    def test_get_physio_state_signature_neutral(self):
        """Test neutral physiological state with zero hormone levels."""
        hormone_levels = {
            'cortisol': 0.0,
            'dopamine': 0.0,
            'oxytocin': 0.0,
            'serotonin': 0.0,
            'adrenaline': 0.0
        }
        signature = self.vp.get_physio_state_signature(hormone_levels)
        self.assertAlmostEqual(signature['heart_rate'], 60.0)
        self.assertAlmostEqual(signature['neural_excitation'], 0.0)
        self.assertAlmostEqual(signature['temperature_shift'], 0.0)
        self.assertAlmostEqual(signature['sensory_acuity'], 0.0)

    def test_get_physio_state_signature_stress(self):
        """Test physiological state under stress (high cortisol, adrenaline)."""
        hormone_levels = {
            'cortisol': 0.8,
            'dopamine': 0.1,
            'oxytocin': 0.1,
            'serotonin': 0.1,
            'adrenaline': 0.7
        }
        signature = self.vp.get_physio_state_signature(hormone_levels)
        self.assertGreater(signature['heart_rate'], 60.0)
        self.assertGreater(signature['neural_excitation'], 0.0)
        self.assertGreater(signature['temperature_shift'], 0.0)
        self.assertGreater(signature['sensory_acuity'], 0.0)

    def test_get_physio_state_signature_joy(self):
        """Test physiological state with joy (high dopamine, serotonin)."""
        hormone_levels = {
            'cortisol': 0.1,
            'dopamine': 0.9,
            'oxytocin': 0.5,
            'serotonin': 0.8,
            'adrenaline': 0.0
        }
        signature = self.vp.get_physio_state_signature(hormone_levels)
        self.assertGreater(signature['heart_rate'], 60.0)
        self.assertGreater(signature['neural_excitation'], 0.0)
        self.assertLess(signature['temperature_shift'], 0.0) # Joy might slightly cool down
        self.assertGreater(signature['sensory_acuity'], 0.0)

    def test_get_physio_state_signature_edge_cases(self):
        """Test physiological state with max hormone levels."""
        hormone_levels = {
            'cortisol': 1.0,
            'dopamine': 1.0,
            'oxytocin': 1.0,
            'serotonin': 1.0,
            'adrenaline': 1.0
        }
        signature = self.vp.get_physio_state_signature(hormone_levels)
        self.assertAlmostEqual(signature['heart_rate'], 100.0) # Max heart rate
        self.assertAlmostEqual(signature['neural_excitation'], 1.0) # Max neural excitation

if __name__ == '__main__':
    unittest.main()

