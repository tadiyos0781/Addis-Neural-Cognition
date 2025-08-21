import pytest
from unittest.mock import MagicMock, AsyncMock, patch
import sys
import os
import asyncio

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from soul.orchestrator import SoulOrchestrator
from db_interface import DatabaseManager
from heart.orchestrator import HeartOrchestrator
from health.manager import HealthManager
from soul.internal_monologue import InternalMonologueModeler
from soul.expression_protocol import UnifiedExpressionProtocol

@pytest.fixture
def mock_soul_orchestrator():
    mock_db_manager = MagicMock(spec=DatabaseManager)
    mock_heart_orchestrator = MagicMock(spec=HeartOrchestrator)
    mock_health_manager = MagicMock(spec=HealthManager)
    mock_internal_monologue_modeler = MagicMock(spec=InternalMonologueModeler)
    mock_expression_protocol = MagicMock(spec=UnifiedExpressionProtocol)
    mock_priority_learning_queue = MagicMock()
    mock_truth_recognizer = MagicMock()
    mock_emotion_crystallizer = MagicMock()

    soul_orchestrator = SoulOrchestrator(
        db_manager=mock_db_manager,
        health_manager=mock_health_manager,
        heart_orchestrator=mock_heart_orchestrator,
        emotion_crystallizer=mock_emotion_crystallizer,
        priority_learning_queue=mock_priority_learning_queue,
        truth_recognizer=mock_truth_recognizer,
        imm_instance=mock_internal_monologue_modeler,
        expression_protocol_instance=mock_expression_protocol
    )
    return soul_orchestrator

class TestSoulOrchestrator:

    @pytest.mark.asyncio
    async def test_live_loop_initial_state(self, mock_soul_orchestrator):
        """Test the live loop's initial state and basic interactions."""
        # To prevent the live loop from running indefinitely, we'll mock the asyncio.sleep call
        # within the live loop to break out of it immediately.
        with patch("asyncio.sleep", new_callable=AsyncMock) as mock_sleep:
            mock_sleep.side_effect = asyncio.CancelledError # Raise CancelledError to stop the loop
            
            # We need to run the live loop in a separate task and then cancel it
            live_task = asyncio.create_task(mock_soul_orchestrator.live())
            
            try:
                await live_task
            except asyncio.CancelledError:
                pass # Expected to be cancelled
            
            mock_sleep.assert_called_once() # Ensure sleep was called at least once
            # Additional assertions can be added here to check initial state after one iteration

    @pytest.mark.asyncio
    async def test_loneliness_trigger(self, mock_soul_orchestrator):
        """Test that loneliness triggers an emotional event."""
        mock_soul_orchestrator.last_interaction_time = 0  # Simulate long time since last interaction
        with patch.object(mock_soul_orchestrator.heart_orchestrator, 'process_event_and_get_response') as mock_process_event:
            with patch('soul.orchestrator.time.time', return_value=mock_soul_orchestrator.loneliness_threshold + 1):
                await mock_soul_orchestrator._check_loneliness() # Call the specific method being tested
                mock_process_event.assert_called_with("EXISTENTIAL_LONELINESS")

    @pytest.mark.asyncio
    async def test_boredom_trigger(self, mock_soul_orchestrator):
        """Test that boredom triggers a curiosity cycle."""
        mock_soul_orchestrator.last_new_fact_time = 0  # Simulate long time since last fact learned
        with patch.object(mock_soul_orchestrator.heart_orchestrator, "process_event_and_get_response") as mock_process_event:
            with patch("soul.orchestrator.time.time", return_value=mock_soul_orchestrator.boredom_threshold + 1):
                await mock_soul_orchestrator._check_boredom() # Call the specific method being tested
                mock_process_event.assert_called_with("EXISTENTIAL_BOREDOM")

    @pytest.mark.asyncio
    async def test_dream_cycle_trigger(self, mock_soul_orchestrator):
        """Test that dream cycle is triggered periodically."""
        mock_soul_orchestrator.last_dream_cycle_time = 0  # Simulate long time since last dream cycle
        with patch.object(mock_soul_orchestrator.db_manager, 'get_random_significant_memory', return_value=[{'id': '123', 'emotional_resonance': {}, 'properties': {'name': 'test_memory'}}]) as mock_get_memory:
            with patch.object(mock_soul_orchestrator.imm, 'synthesize', return_value=MagicMock(synthesized_internal_thought='test')) as mock_synthesize:
                await mock_soul_orchestrator._dream_cycle() # Call the specific method being tested
                mock_get_memory.assert_called_once()
                mock_synthesize.assert_called_once()

