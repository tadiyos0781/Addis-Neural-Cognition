import unittest
from unittest.mock import MagicMock, patch
import sys
import os

# Add the project root to the Python path to allow imports from other modules
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from cognitive_synthesis_engine import CognitiveSynthesisEngine
from db_interface import DatabaseManager
from models import StructuredTriple

class TestCognitiveSynthesisEngine(unittest.TestCase):

    def setUp(self):
        self.mock_db_manager = MagicMock(spec=DatabaseManager)
        self.cse = CognitiveSynthesisEngine(db_manager=self.mock_db_manager)

    def test_extract_propositions_simple_sentence(self):
        """Test proposition extraction from a simple sentence."""
        text = "Socrates is a man."
        propositions = self.cse._extract_propositions(text)
        self.assertIsInstance(propositions, list)
        self.assertEqual(len(propositions), 1)
        self.assertIsInstance(propositions[0], StructuredTriple)
        self.assertEqual(propositions[0].subject, "Socrates")
        self.assertEqual(propositions[0].relationship, "IS_A")
        self.assertEqual(propositions[0].object, "man")

    def test_extract_propositions_multiple_sentences(self):
        """Test proposition extraction from multiple sentences."""
        text = "Birds fly. Fish swim. Dogs bark."
        propositions = self.cse._extract_propositions(text)
        self.assertEqual(len(propositions), 3)
        self.assertEqual(propositions[0].subject, "Birds")
        self.assertEqual(propositions[1].subject, "Fish")
        self.assertEqual(propositions[2].subject, "Dogs")

    def test_extract_propositions_no_triples(self):
        """Test proposition extraction from text with no clear triples."""
        text = "Hello world. How are you?"
        propositions = self.cse._extract_propositions(text)
        self.assertEqual(len(propositions), 0)

    @patch("cognitive_synthesis_engine.logger")
    def test_reconcile_knowledge_no_contradiction(self, mock_logger):
        """Test reconciliation when no contradiction exists."""
        new_triple = StructuredTriple(subject="Socrates", relationship="IS_A", object="Man")
        self.mock_db_manager.query_fact.return_value = [] # No existing facts
        
        reconciled_triples = self.cse._reconcile_knowledge([new_triple])
        self.assertEqual(len(reconciled_triples), 1)
        self.assertEqual(reconciled_triples[0], new_triple)
        mock_logger.info.assert_called_with("No contradiction found for Socrates IS_A Man.")

    @patch("cognitive_synthesis_engine.logger")
    def test_reconcile_knowledge_with_contradiction(self, mock_logger):
        """Test reconciliation when a contradiction exists."""
        new_triple = StructuredTriple(subject="Socrates", relationship="IS_A", object="Immortal")
        # Simulate existing knowledge that Socrates is NOT Immortal
        self.mock_db_manager.query_fact.side_effect = [
            ["Man"], # For IS_A Man
            ["Mortal"] # For IS_A Mortal
        ]
        
        # Mock the learn_fact to avoid actual DB interaction
        self.mock_db_manager.learn_fact.return_value = None

        # This test needs to be refined based on actual contradiction logic in CSE
        # For now, assuming it just logs and proceeds or discards.
        reconciled_triples = self.cse._reconcile_knowledge([new_triple])
        
        # Depending on CSE's actual contradiction handling, this might be 0 or 1
        # Assuming for now it logs and still includes it if no explicit discard logic.
        # If CSE is supposed to discard, this assertion needs to change.
        self.assertEqual(len(reconciled_triples), 1) # Or 0 if it discards
        mock_logger.warning.assert_called_with("Contradiction detected for Socrates IS_A Immortal. This fact will not be learned.")

    def test_process_text(self):
        """Test the end-to-end process_text method."""
        text = "The sun is a star. Stars are big."
        
        # Mock internal methods to control behavior
        self.cse._extract_propositions = MagicMock(return_value=[
            StructuredTriple(subject="sun", relationship="IS_A", object="star"),
            StructuredTriple(subject="Stars", relationship="ARE", object="big")
        ])
        self.cse._reconcile_knowledge = MagicMock(side_effect=lambda x: x) # Pass through
        self.mock_db_manager.learn_fact.return_value = None

        self.cse.process_text(text)
        
        self.cse._extract_propositions.assert_called_once_with(text)
        self.cse._reconcile_knowledge.assert_called_once()
        self.assertEqual(self.mock_db_manager.learn_fact.call_count, 2)
        self.mock_db_manager.learn_fact.assert_any_call(StructuredTriple(subject="sun", relationship="IS_A", object="star"))
        self.mock_db_manager.learn_fact.assert_any_call(StructuredTriple(subject="Stars", relationship="ARE", object="big"))

if __name__ == '__main__':
    unittest.main()

