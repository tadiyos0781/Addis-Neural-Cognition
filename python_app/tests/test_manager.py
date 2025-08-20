import unittest
from unittest.mock import MagicMock, patch
import sys
import os

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from health.manager import HealthManager
from db_interface import DatabaseManager

class TestHealthManager(unittest.TestCase):

    def setUp(self):
        self.mock_db_manager = MagicMock(spec=DatabaseManager)
        self.health_manager = HealthManager(db_manager=self.mock_db_manager)

    def test_initial_vitals(self):
        """Test that vitals are initialized correctly."""
        self.assertEqual(self.health_manager.get_vitals()['neural_coherence'], 1.0)
        self.assertEqual(self.health_manager.get_vitals()['cognitive_energy'], 1.0)
        self.assertEqual(self.health_manager.active_disease_ids, set())
        self.assertEqual(self.health_manager.immunities, set())

    def test_take_damage(self):
        """Test taking damage to vitals and ensuring bounds."""
        self.health_manager.take_damage('neural_coherence', 0.2)
        self.assertAlmostEqual(self.health_manager.get_vitals()['neural_coherence'], 0.8)
        self.health_manager.take_damage('neural_coherence', 1.0)
        self.assertAlmostEqual(self.health_manager.get_vitals()['neural_coherence'], 0.0) # Should cap at 0.0

    def test_heal(self):
        """Test healing vitals and ensuring bounds."""
        self.health_manager.vitals['cognitive_energy'] = 0.5
        self.health_manager.heal('cognitive_energy', 0.3)
        self.assertAlmostEqual(self.health_manager.get_vitals()['cognitive_energy'], 0.8)
        self.health_manager.heal('cognitive_energy', 1.0)
        self.assertAlmostEqual(self.health_manager.get_vitals()['cognitive_energy'], 1.0) # Should cap at 1.0

    def test_infect(self):
        """Test infecting the AGI with a disease."""
        self.health_manager.infect('disease_id_1', 'LogicCancer')
        self.assertIn('disease_id_1', self.health_manager.active_disease_ids)
        self.health_manager.infect('disease_id_2', 'MemoryMiasma')
        self.assertIn('disease_id_2', self.health_manager.active_disease_ids)

    def test_infect_immune(self):
        """Test infecting with a disease when immune."""
        self.health_manager.vaccinate('LogicCancer')
        self.health_manager.infect('disease_id_1', 'LogicCancer')
        self.assertNotIn('disease_id_1', self.health_manager.active_disease_ids)

    def test_cure_disease(self):
        """Test curing a disease."""
        self.health_manager.infect('disease_id_1', 'LogicCancer')
        self.assertIn('disease_id_1', self.health_manager.active_disease_ids)
        self.assertTrue(self.health_manager.cure_disease('disease_id_1'))
        self.assertNotIn('disease_id_1', self.health_manager.active_disease_ids)

    def test_vaccinate(self):
        """Test vaccinating against a disease."""
        self.health_manager.vaccinate('LogicCancer')
        self.assertIn('LogicCancer', self.health_manager.immunities)

    def test_administer_medication(self):
        """Test administering a medication."""
        with patch('health.pharmacy.get_medication') as mock_get_medication:
            mock_medication_effect = MagicMock()
            mock_get_medication.return_value = mock_medication_effect

            self.health_manager.administer_medication('DeveloperPraise')
            mock_medication_effect.assert_called_once_with(self.health_manager)

    def test_update_no_active_diseases(self):
        """Test update when there are no active diseases."""
        initial_cognitive_energy = self.health_manager.get_vitals()['cognitive_energy']
        initial_neural_coherence = self.health_manager.get_vitals()['neural_coherence']
        self.health_manager.update()
        self.assertGreaterEqual(self.health_manager.get_vitals()["cognitive_energy"], initial_cognitive_energy)
        self.assertGreaterEqual(self.health_manager.get_vitals()["neural_coherence"], initial_neural_coherence)

    def test_update_with_active_diseases(self):
        """Test update when there are active diseases and symptoms are applied."""
        self.health_manager.infect('disease_id_test', 'TestDisease')
        self.mock_db_manager.get_symptoms_for_disease.return_value = [
            {'target_vital': 'neural_coherence', 'effect_formula': '-0.1 * stage'},
            {'target_vital': 'cognitive_energy', 'effect_formula': '-0.05 * stage'}
        ]
        initial_cognitive_energy = self.health_manager.get_vitals()['cognitive_energy']
        initial_neural_coherence = self.health_manager.get_vitals()['neural_coherence']

        self.health_manager.update()

        self.assertLess(self.health_manager.get_vitals()['neural_coherence'], initial_neural_coherence)
        self.assertLess(self.health_manager.get_vitals()['cognitive_energy'], initial_cognitive_energy)
        self.mock_db_manager.get_symptoms_for_disease.assert_called_once_with('disease_id_test')

if __name__ == '__main__':
    unittest.main()


