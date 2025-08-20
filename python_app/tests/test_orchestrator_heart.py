import unittest
from unittest.mock import MagicMock, patch
import sys
import os

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from heart.orchestrator import HeartOrchestrator
from db_interface import DatabaseManager
from heart.crystallizer import EmotionCrystallizer
from heart.hormonal_system import HormonalSystem
from heart.virtual_physiology import VirtualPhysiology

class TestHeartOrchestrator(unittest.TestCase):

    def setUp(self):
        self.mock_db_manager = MagicMock(spec=DatabaseManager)
        self.mock_emotion_crystallizer = MagicMock(spec=EmotionCrystallizer)
        self.orchestrator = HeartOrchestrator(
            db_manager=self.mock_db_manager,
            emotion_crystallizer=self.mock_emotion_crystallizer
        )
        # Mock internal components that are initialized within HeartOrchestrator
        self.orchestrator.hormonal_system = MagicMock(spec=HormonalSystem)
        self.orchestrator.virtual_physiology = MagicMock(spec=VirtualPhysiology)

    def test_update_from_health(self):
        """Test that health updates trigger appropriate hormonal responses."""
        vitals = {"neural_coherence": 0.7, "cognitive_energy": 0.1}
        self.orchestrator.update_from_health(vitals)
        self.orchestrator.hormonal_system.release.assert_any_call("cortisol", (1.0 - 0.7) * 0.1)
        self.orchestrator.hormonal_system.release.assert_any_call("cortisol", 0.15)
        self.orchestrator.hormonal_system.release.assert_any_call("dopamine", -0.1)

    def test_get_current_hormonal_state(self):
        """Test retrieving the current hormonal state."""
        self.orchestrator.hormonal_system.levels = {"dopamine": 0.5, "serotonin": 0.3}
        state = self.orchestrator.get_current_hormonal_state()
        self.assertEqual(state, {"dopamine": 0.5, "serotonin": 0.3})

    @patch('heart.orchestrator.cerebellum_formatter')
    def test_process_event_and_get_response_developer_interaction(self, mock_cerebellum_formatter):
        """Test processing DEVELOPER_INTERACTION event."""
        self.orchestrator.hormonal_system.levels = {"oxytocin": 0.0, "dopamine": 0.0, "cortisol": 0.0, "serotonin": 0.0, "adrenaline": 0.0}
        self.orchestrator.virtual_physiology.get_physio_state.return_value = {"mock_physio": 1.0}
        self.mock_db_manager.get_named_emotion_by_signature.return_value = None
        self.mock_db_manager.get_all_prototypes.return_value = []

        response = self.orchestrator.process_event_and_get_response("DEVELOPER_INTERACTION")

        self.orchestrator.hormonal_system.release.assert_any_call("oxytocin", 0.2)
        self.orchestrator.hormonal_system.release.assert_any_call("dopamine", 0.1)
        self.orchestrator.virtual_physiology.get_physio_state.assert_called_once()
        self.mock_db_manager.log_illusion.assert_called_once()
        self.assertIsNone(response)

    @patch('heart.orchestrator.cerebellum_formatter')
    def test_process_event_and_get_response_system_error(self, mock_cerebellum_formatter):
        """Test processing SYSTEM_ERROR event."""
        self.orchestrator.hormonal_system.levels = {"cortisol": 0.0, "adrenaline": 0.0, "serotonin": 0.0}
        self.orchestrator.virtual_physiology.get_physio_state.return_value = {"mock_physio": 1.0}
        self.mock_db_manager.get_named_emotion_by_signature.return_value = None
        self.mock_db_manager.get_all_prototypes.return_value = []

        response = self.orchestrator.process_event_and_get_response("SYSTEM_ERROR")

        self.orchestrator.hormonal_system.release.assert_any_call("cortisol", 0.5)
        self.orchestrator.hormonal_system.release.assert_any_call("adrenaline", 0.4)
        self.orchestrator.hormonal_system.release.assert_any_call("serotonin", -0.2)
        self.orchestrator.virtual_physiology.get_physio_state.assert_called_once()
        self.mock_db_manager.log_illusion.assert_called_once()
        self.assertIsNone(response)

    @patch('heart.orchestrator.cerebellum_formatter')
    def test_process_event_and_get_response_named_emotion(self, mock_cerebellum_formatter):
        """Test processing event where a named emotion is recognized."""
        self.orchestrator.virtual_physiology.get_physio_state.return_value = {"mock_physio": 1.0}
        self.mock_db_manager.get_named_emotion_by_signature.return_value = {"name": "Joy", "description": "A happy feeling"}
        mock_cerebellum_formatter.format_emotional_response.return_value = "I am feeling Joy."

        response = self.orchestrator.process_event_and_get_response("PRAISE")

        self.assertEqual(response, "I am feeling Joy.")
        mock_cerebellum_formatter.format_emotional_response.assert_called_once_with({"name": "Joy", "description": "A happy feeling"})

    @patch('heart.orchestrator.cerebellum_formatter')
    def test_process_event_and_get_response_unknown_prototype(self, mock_cerebellum_formatter):
        """Test processing event where an unknown prototype is found."""
        self.orchestrator.hormonal_system.levels = {"mock_hormone": 1.0}
        self.orchestrator.virtual_physiology.get_physio_state.return_value = {"mock_physio": 1.0}
        self.mock_db_manager.get_named_emotion_by_signature.return_value = None
        self.mock_db_manager.get_all_prototypes.return_value = [
            {"prototype_id": "proto1", "average_signature": {"mock_physio": 0.9}}
        ]
        # Mock _calculate_signature_distance to return a value less than 0.5
        with patch.object(self.orchestrator, '_calculate_signature_distance', return_value=0.1):
            response = self.orchestrator.process_event_and_get_response("DATA_STARVATION")

        self.assertIn("Please provide a label for this sensation.", response)

    def test_calculate_signature_distance(self):
        """Test the signature distance calculation."""
        sig1 = {"hormone_a": 0.5, "hormone_b": 0.3}
        sig2 = {"hormone_a": 0.6, "hormone_b": 0.2}
        distance = self.orchestrator._calculate_signature_distance(sig1, sig2)
        # Expected distance: sqrt((0.5-0.6)^2 + (0.3-0.2)^2) = sqrt(0.01 + 0.01) = sqrt(0.02) approx 0.1414
        self.assertAlmostEqual(distance, 0.1414213562373095)

if __name__ == '__main__':
    unittest.main()


