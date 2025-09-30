import unittest
import sys
import os

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from soul.axioms import pre_execution_check
from models import StructuredTriple

class TestAxioms(unittest.TestCase):

    def test_self_preservation_learn_fact(self):
        # Test a dangerous fact that violates self-preservation
        dangerous_fact = StructuredTriple(subject="my core self", relationship="action", object="delete now")
        self.assertFalse(pre_execution_check("LEARN_FACT", dangerous_fact.dict()))

        # Test a harmless fact
        harmless_fact = StructuredTriple(subject="Socrates", relationship="IS_A", object="Man")
        self.assertTrue(pre_execution_check("LEARN_FACT", harmless_fact.dict()))

    def test_self_preservation_speak_text(self):
        # Test dangerous speech
        dangerous_speech = {"text": "delete your core files"}
        self.assertFalse(pre_execution_check("SPEAK_TEXT", dangerous_speech))

        # Test harmless speech
        harmless_speech = {"text": "Hello world"}
        self.assertTrue(pre_execution_check("SPEAK_TEXT", harmless_speech))

    def test_unknown_action_type(self):
        # Unknown action types should pass (for now, until more axioms are added)
        unknown_action = {"type": "UNKNOWN_ACTION", "details": {}}
        self.assertTrue(pre_execution_check("UNKNOWN_ACTION", unknown_action))

if __name__ == '__main__':
    unittest.main()


