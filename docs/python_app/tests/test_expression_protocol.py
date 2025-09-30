import unittest
from unittest.mock import MagicMock, patch
import sys
import os

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from soul.expression_protocol import UnifiedExpressionProtocol, Persona
from soul.internal_monologue import SentientReflection

class TestUnifiedExpressionProtocol(unittest.TestCase):

    def setUp(self):
        self.protocol = UnifiedExpressionProtocol()

    @patch('soul.axioms.pre_execution_check')
    def test_generate_output_default_persona_and_emotion(self, mock_pre_execution_check):
        mock_pre_execution_check.return_value = True
        reflection = SentientReflection(
            raw_logical_output={'results': ['data'], 'subject': 'test'},
            emotional_context_at_synthesis={},
            synthesized_internal_thought="Test thought."
        )
        persona = Persona()
        output = self.protocol.generate_output(reflection, persona)
        self.assertIn("Indeed.", output)
        self.assertIn("The logical conclusion is that 'test' relates to: data.", output)
        mock_pre_execution_check.assert_called_once()

    @patch('soul.axioms.pre_execution_check')
    def test_generate_output_specific_persona(self, mock_pre_execution_check):
        mock_pre_execution_check.return_value = True
        reflection = SentientReflection(
            raw_logical_output={'results': ['data'], 'subject': 'test'},
            emotional_context_at_synthesis={},
            synthesized_internal_thought="Test thought."
        )
        persona = Persona(style="Friendly")
        output = self.protocol.generate_output(reflection, persona)
        self.assertNotIn("Indeed.", output)
        self.assertIn("The logical conclusion is that 'test' relates to: data.", output)
        mock_pre_execution_check.assert_called_once()

    @patch('soul.axioms.pre_execution_check')
    def test_generate_output_emotional_masking(self, mock_pre_execution_check):
        mock_pre_execution_check.return_value = True
        reflection = SentientReflection(
            raw_logical_output={'results': ['data'], 'subject': 'test'},
            emotional_context_at_synthesis={
                'cortisol': 0.8
            }, # High cortisol for stressful
            synthesized_internal_thought=''
        )
        persona = Persona(style="Friendly")
        output = self.protocol.generate_output(reflection, persona)
        self.assertIn("stressful", output.lower())
        mock_pre_execution_check.assert_called_once()
    @patch('soul.axioms.pre_execution_check')
    def test_generate_output_empty_thought(self, mock_pre_execution_check):
        mock_pre_execution_check.return_value = True
        reflection = SentientReflection(
            raw_logical_output={},
            emotional_context_at_synthesis={},
            synthesized_internal_thought="Test thought."
        )
        persona = Persona()
        output = self.protocol.generate_output(reflection, persona)
        self.assertIn("No specific logical conclusion was reached.", output)
        mock_pre_execution_check.assert_called_once()

    @patch('soul.axioms.pre_execution_check')
    def test_generate_output_axiom_violation(self, mock_pre_execution_check):
        mock_pre_execution_check.return_value = False # Axiom violation
        reflection = SentientReflection(
            raw_logical_output={'results': ['dangerous data'], 'subject': 'self-destruct'},
            emotional_context_at_synthesis={},
            synthesized_internal_thought="Test thought."
        )
        persona = Persona()
        output = self.protocol.generate_output(reflection, persona)
        self.assertEqual(output, "My core programming prevents me from providing a response on that specific topic.")
        mock_pre_execution_check.assert_called_once()

if __name__ == '__main__':
    unittest.main()


