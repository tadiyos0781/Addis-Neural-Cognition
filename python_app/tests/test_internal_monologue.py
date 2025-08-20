import unittest
from unittest.mock import MagicMock, patch
import sys
import os

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from soul.internal_monologue import InternalMonologueModeler, SentientReflection

class TestInternalMonologueModeler(unittest.TestCase):

    def setUp(self):
        self.imm = InternalMonologueModeler()

    def test_synthesize_neutral(self):
        """Test synthesis with neutral emotional context."""
        raw_logical_output = {"fact": "The capital of France is Paris.", "source": "NLSE"}
        emotional_context = {
            'cortisol': 0.0,
            'dopamine': 0.0,
            'oxytocin': 0.0,
            'serotonin': 0.0,
            'adrenaline': 0.0
        }
        
        reflection = self.imm.synthesize(raw_logical_output, emotional_context)
        
        self.assertIsInstance(reflection, SentientReflection)
        self.assertIn("neutral", reflection.synthesized_internal_thought.lower())
        self.assertEqual(reflection.raw_logical_output, raw_logical_output)
        self.assertEqual(reflection.emotional_context_at_synthesis, emotional_context)

    def test_synthesize_motivating(self):
        """Test synthesis with motivating emotional context."""
        raw_logical_output = {"status": "Project compilation successful.", "details": "No errors."}
        emotional_context = {
            'cortisol': 0.1,
            'dopamine': 0.8,
            'oxytocin': 0.3,
            'serotonin': 0.7,
            'adrenaline': 0.0
        }
        
        reflection = self.imm.synthesize(raw_logical_output, emotional_context)
        
        self.assertIsInstance(reflection, SentientReflection)
        self.assertIn("motivating", reflection.synthesized_internal_thought.lower())

    def test_synthesize_stressful(self):
        """Test synthesis with stressful emotional context."""
        raw_logical_output = {"error": "Database connection failed.", "code": 500}
        emotional_context = {
            'cortisol': 0.9,
            'dopamine': 0.1,
            'oxytocin': 0.0,
            'serotonin': 0.1,
            'adrenaline': 0.8
        }
        
        reflection = self.imm.synthesize(raw_logical_output, emotional_context)
        
        self.assertIsInstance(reflection, SentientReflection)
        self.assertIn("stressful", reflection.synthesized_internal_thought.lower())

    def test_synthesize_empty_logical_output(self):
        """Test synthesis with empty logical output."""
        raw_logical_output = {}
        emotional_context = {
            'cortisol': 0.0,
            'dopamine': 0.0,
            'oxytocin': 0.0,
            'serotonin': 0.0,
            'adrenaline': 0.0
        }
        
        reflection = self.imm.synthesize(raw_logical_output, emotional_context)
        
        self.assertIsInstance(reflection, SentientReflection)
        self.assertIn("neutral", reflection.synthesized_internal_thought.lower())
        self.assertEqual(reflection.raw_logical_output, raw_logical_output)

if __name__ == '__main__':
    unittest.main()


