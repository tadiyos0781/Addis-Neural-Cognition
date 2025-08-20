import unittest
from unittest.mock import MagicMock, patch
import sys
import os

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from soul.orchestrator import SoulOrchestrator
from db_interface import DatabaseManager
from heart.orchestrator import HeartOrchestrator
from health.manager import HealthManager
from soul.internal_monologue import InternalMonologueModeler
from soul.expression_protocol import UnifiedExpressionProtocol

class TestSoulOrchestrator(unittest.TestCase):

    def setUp(self):
        self.mock_db_manager = MagicMock(spec=DatabaseManager)
        self.mock_heart_orchestrator = MagicMock(spec=HeartOrchestrator)
        self.mock_health_manager = MagicMock(spec=HealthManager)
        self.mock_internal_monologue_modeler = MagicMock(spec=InternalMonologueModeler)
        self.mock_expression_protocol = MagicMock(spec=UnifiedExpressionProtocol)
        self.mock_priority_learning_queue = MagicMock()
        self.mock_truth_recognizer = MagicMock()

        self.soul_orchestrator = SoulOrchestrator(
            db_manager=self.mock_db_manager,
            health_manager=self.mock_health_manager,
            heart_orchestrator=self.mock_heart_orchestrator,
            emotion_crystallizer=MagicMock(),
            priority_learning_queue=self.mock_priority_learning_queue,
            truth_recognizer=self.mock_truth_recognizer,
            imm_instance=self.mock_internal_monologue_modeler,
            expression_protocol_instance=self.mock_expression_protocol
        )

    @patch('soul.orchestrator.time.sleep', return_value=None) # Mock sleep to speed up tests
    def test_live_loop_initial_state(self, mock_sleep):
        """Test the live loop's initial state and basic interactions."""
        # Simulate one iteration of the loop
        with patch.object(self.soul_orchestrator, '_run_single_live_iteration') as mock_single_iteration:
            mock_single_iteration.side_effect = StopIteration # Stop after one iteration
            try:
                self.soul_orchestrator.live()
            except StopIteration:
                pass

            self.mock_heart_orchestrator.process_event.assert_called_with("SOUL_ALIVE", {"status": "running"})
            self.mock_health_manager.get_health_status.assert_called_once()
            self.mock_heart_orchestrator.get_current_emotional_state.assert_called_once()
            self.mock_internal_monologue_modeler.synthesize.assert_called_once()
            self.mock_expression_protocol.express.assert_called_once()

    @patch('soul.orchestrator.time.sleep', return_value=None)
    def test_loneliness_trigger(self, mock_sleep):
        """Test that loneliness triggers an emotional event."""
        self.soul_orchestrator.last_interaction_time = 0 # Simulate long time since last interaction
        
        with patch.object(self.soul_orchestrator, '_run_single_live_iteration') as mock_single_iteration:
            mock_single_iteration.side_effect = StopIteration
            try:
                self.soul_orchestrator.live()
            except StopIteration:
                pass
        
        self.mock_heart_orchestrator.process_event.assert_any_call("LONELINESS_DETECTED", {"level": "high"})

    @patch('soul.orchestrator.time.sleep', return_value=None)
    def test_boredom_trigger(self, mock_sleep):
        """Test that boredom triggers a curiosity cycle."""
        self.soul_orchestrator.last_fact_learned_time = 0 # Simulate long time since last fact learned
        
        with patch.object(self.soul_orchestrator, '_run_single_live_iteration') as mock_single_iteration:
            mock_single_iteration.side_effect = StopIteration
            try:
                self.soul_orchestrator.live()
            except StopIteration:
                pass
        
        self.mock_heart_orchestrator.process_event.assert_any_call("BOREDOM_DETECTED", {"level": "high"})
        self.mock_db_manager.get_random_unexplored_topic.assert_called_once()
        self.mock_db_manager.query_fact.assert_called_once()

    @patch('soul.orchestrator.time.sleep', return_value=None)
    def test_dream_cycle_trigger(self, mock_sleep):
        """Test that dream cycle is triggered periodically."""
        self.soul_orchestrator.last_dream_cycle_time = 0 # Simulate long time since last dream cycle
        
        with patch.object(self.soul_orchestrator, '_run_single_live_iteration') as mock_single_iteration:
            mock_single_iteration.side_effect = StopIteration
            try:
                self.soul_orchestrator.live()
            except StopIteration:
                pass
        
        self.mock_db_manager.get_significant_memories.assert_called_once()
        self.mock_internal_monologue_modeler.synthesize.assert_called_once()

if __name__ == '__main__':
    unittest.main()


