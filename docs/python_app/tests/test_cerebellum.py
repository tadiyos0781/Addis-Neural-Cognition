import unittest
from unittest.mock import MagicMock, patch
import sys
import os

# Add the project root to the Python path to allow imports from other modules
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from cerebellum import Cerebellum
from soul.expression_protocol import UnifiedExpressionProtocol

class TestCerebellum(unittest.TestCase):

    def setUp(self):
        self.mock_expression_protocol = MagicMock(spec=UnifiedExpressionProtocol)
        self.mock_expression_protocol.express = MagicMock()
        self.cerebellum = Cerebellum(expression_protocol=self.mock_expression_protocol)
    def test_formulate_response_simple_thought(self):
        """Test formulating a simple response from a thought."""
        thought = "This is a simple thought."
        emotional_context = {"joy": 0.5}
        
        # Mock the expression protocol's behavior
        self.mock_expression_protocol.express.return_value = "Expressed: This is a simple thought."

        response = self.cerebellum.formulate_response(thought, emotional_context)
        
        self.assertEqual(response, "Expressed: This is a simple thought.")
        self.mock_expression_protocol.express.assert_called_once_with(
            thought,
            emotional_context,
            "default_persona"
        )

    def test_formulate_response_with_persona(self):
        """Test formulating a response with a specified persona."""
        thought = "Another thought."
        emotional_context = {"anger": 0.8}
        persona = "formal"
        
        self.mock_expression_protocol.express.return_value = "Formal: Another thought."

        response = self.cerebellum.formulate_response(thought, emotional_context, persona)
        
        self.assertEqual(response, "Formal: Another thought.")
        self.mock_expression_protocol.express.assert_called_once_with(
            thought,
            emotional_context,
            persona
        )

    def test_formulate_response_empty_thought(self):
        """Test formulating a response with an empty thought."""
        thought = ""
        emotional_context = {"neutral": 0.1}
        
        self.mock_expression_protocol.express.return_value = "Expressed: ."

        response = self.cerebellum.formulate_response(thought, emotional_context)
        
        self.assertEqual(response, "Expressed: .")
        self.mock_expression_protocol.express.assert_called_once_with(
            thought,
            emotional_context,
            "default_persona"
        )

    def test_formulate_response_complex_thought(self):
        """Test formulating a response with a more complex thought structure."""
        thought = {"action": "query", "details": "Socrates is a man"}
        emotional_context = {"curiosity": 0.7}
        
        self.mock_expression_protocol.express.return_value = "Query result: Socrates is a man."

        response = self.cerebellum.formulate_response(thought, emotional_context)
        
        self.assertEqual(response, "Query result: Socrates is a man.")
        self.mock_expression_protocol.express.assert_called_once_with(
            thought,
            emotional_context,
            "default_persona"
        )

if __name__ == '__main__':
    unittest.main()

