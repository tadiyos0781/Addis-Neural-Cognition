import unittest
from unittest.mock import MagicMock, patch
import sys
import os

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from health.pharmacy import developer_praise, self_correction_antidote
from health.manager import HealthManager

class TestPharmacyFunctions(unittest.TestCase):

    def setUp(self):
        self.mock_health_manager = MagicMock(spec=HealthManager)

    def test_developer_praise_effect(self):
        """Test that developer_praise heals cognitive energy and immunity level."""
        developer_praise(self.mock_health_manager)
        self.mock_health_manager.heal.assert_any_call("cognitive_energy", 0.2)
        self.mock_health_manager.heal.assert_any_call("immunity_level", 0.1)
        self.assertEqual(self.mock_health_manager.heal.call_count, 2)

    def test_self_correction_antidote_success(self):
        """Test that self_correction_antidote cures a disease and vaccinates."""
        disease_id = "test_disease_id"
        disease_name = "TestDisease"
        self.mock_health_manager.cure_disease.return_value = True

        self_correction_antidote(self.mock_health_manager, disease_id=disease_id, disease_name=disease_name)

        self.mock_health_manager.cure_disease.assert_called_once_with(disease_id)
        self.mock_health_manager.heal.assert_called_once_with("neural_coherence", 0.25)
        self.mock_health_manager.vaccinate.assert_called_once_with(disease_name)

    def test_self_correction_antidote_failure(self):
        """Test that self_correction_antidote does nothing if cure fails."""
        disease_id = "test_disease_id"
        disease_name = "TestDisease"
        self.mock_health_manager.cure_disease.return_value = False

        self_correction_antidote(self.mock_health_manager, disease_id=disease_id, disease_name=disease_name)

        self.mock_health_manager.cure_disease.assert_called_once_with(disease_id)
        self.mock_health_manager.heal.assert_not_called()
        self.mock_health_manager.vaccinate.assert_not_called()

    def test_self_correction_antidote_missing_args(self):
        """Test that self_correction_antidote logs error if args are missing."""
        with self.assertLogs('health.pharmacy', level='ERROR') as cm:
            self_correction_antidote(self.mock_health_manager)
            self.assertIn("PHARMACY: 'SelfCorrectionAntidote' requires 'disease_id' and 'disease_name' to target.", cm.output[0])
        self.mock_health_manager.cure_disease.assert_not_called()

if __name__ == '__main__':
    unittest.main()


