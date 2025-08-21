
import pytest
from unittest.mock import MagicMock, patch
import sys
import os

# Add the project root to the Python path to allow imports from other modules
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from cognitive_synthesis_engine import CognitiveSynthesisEngine
from db_interface import DatabaseManager
from models import StructuredTriple

@pytest.fixture
def mock_db_manager():
    return MagicMock(spec=DatabaseManager)

@pytest.fixture
def mock_truth_recognizer():
    return MagicMock(spec=TruthRecognizer)
@pytest.fixture
def cse(mock_db_manager, mock_truth_recognizer):
    return CognitiveSynthesisEngine(db_manager=mock_db_manager, truth_recognizer=mock_truth_recognizer)
class TestCognitiveSynthesisEngine:

    @patch("truth_recognizer.TruthRecognizer")
    def test_extract_propositions_simple_sentence(self, MockTruthRecognizer, cse):
        mock_tr_instance = MockTruthRecognizer.return_value
        mock_tr_instance.text_to_triples.return_value = [
            StructuredTriple(subject="Socrates", relationship="IS_A", object="man")
        ]
        text = "Socrates is a man."
        propositions = cse._extract_propositions(text)
        assert isinstance(propositions, list)
        assert len(propositions) == 1
        assert isinstance(propositions[0], StructuredTriple)
        assert propositions[0].subject == "Socrates"
        assert propositions[0].relationship == "IS_A"
        assert propositions[0].object == "man"

    @patch("truth_recognizer.TruthRecognizer")
    def test_extract_propositions_multiple_sentences(self, MockTruthRecognizer, cse):
        mock_tr_instance = MockTruthRecognizer.return_value
        mock_tr_instance.text_to_triples.return_value = [
            StructuredTriple(subject="Birds", relationship="HAS_VERB_ACTION", object="fly"),
            StructuredTriple(subject="Fish", relationship="HAS_VERB_ACTION", object="swim"),
            StructuredTriple(subject="Dogs", relationship="HAS_VERB_ACTION", object="bark")
        ]
        text = "Birds fly. Fish swim. Dogs bark."
        propositions = cse._extract_propositions(text)
        assert len(propositions) == 3
        assert propositions[0].subject == "Birds"
        assert propositions[1].subject == "Fish"
        assert propositions[2].subject == "Dogs"

    @patch("truth_recognizer.TruthRecognizer")
    def test_extract_propositions_no_triples(self, MockTruthRecognizer, cse):
        mock_tr_instance = MockTruthRecognizer.return_value
        mock_tr_instance.text_to_triples.return_value = []
        text = "Hello world. How are you?"
        propositions = cse._extract_propositions(text)
        assert len(propositions) == 0

    @patch("cognitive_synthesis_engine.logger")
    def test_reconcile_knowledge_no_contradiction(self, mock_logger, cse, mock_db_manager):
        """Test reconciliation when no contradiction exists."""
        new_triple = StructuredTriple(subject="Socrates", relationship="IS_A", object="Man")
        mock_db_manager.query_fact.return_value = [] # No existing facts
        
        reconciled_triples = cse._reconcile_knowledge([new_triple])
        assert len(reconciled_triples) == 1
        assert reconciled_triples[0] == new_triple
        mock_logger.info.assert_called_with("No contradiction found for Socrates IS_A Man.")

    @patch("cognitive_synthesis_engine.logger")
    def test_reconcile_knowledge_with_contradiction(self, mock_logger, cse, mock_db_manager):
        """Test reconciliation when a contradiction exists."""
        new_triple = StructuredTriple(subject="Socrates", relationship="IS_A", object="Immortal")
        # Simulate existing knowledge that Socrates is NOT Immortal
        mock_db_manager.query_fact.side_effect = [
            ["Man"], # For IS_A Man
            ["Mortal"] # For IS_A Mortal
        ]
        
        # Mock the learn_fact to avoid actual DB interaction
        mock_db_manager.learn_fact.return_value = None

        reconciled_triples = cse._reconcile_knowledge([new_triple])
        
        assert len(reconciled_triples) == 1 # Or 0 if it discards
        mock_logger.warning.assert_called_with("Contradiction detected for Socrates IS_A Immortal. This fact will not be learned.")

    def test_process_text(self, cse, mock_db_manager):
        """Test the end-to-end process_text method."""
        text = "The sun is a star. Stars are big."
        
        # Mock internal methods to control behavior
        cse._extract_propositions = MagicMock(return_value=[
            StructuredTriple(subject="sun", relationship="IS_A", object="star"),
            StructuredTriple(subject="Stars", relationship="ARE", object="big")
        ])
        cse._reconcile_knowledge = MagicMock(side_effect=lambda x: x) # Pass through
        mock_db_manager.learn_fact.return_value = None

        cse.process_text(text)
        
        cse._extract_propositions.assert_called_once_with(text)
        cse._reconcile_knowledge.assert_called_once()
        assert mock_db_manager.learn_fact.call_count == 2
        mock_db_manager.learn_fact.assert_any_call(StructuredTriple(subject="sun", relationship="IS_A", object="star"))
        mock_db_manager.learn_fact.assert_any_call(StructuredTriple(subject="Stars", relationship="ARE", object="big"))





