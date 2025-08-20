import unittest
from unittest.mock import MagicMock, patch
import sys
import os

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from health.judiciary import Judiciary, Verdict
from db_interface import DatabaseManager

class TestJudiciary(unittest.TestCase):

    def setUp(self):
        self.mock_db_manager = MagicMock(spec=DatabaseManager)
        self.judiciary = Judiciary(db_manager_instance=self.mock_db_manager)

    def test_adjudicate_knowledgeable_error(self):
        """Test adjudication of a knowledgeable error."""
        error_info = {
            "type": "KNOWLEDGEABLE_ERROR",
            "details": {"some_detail": "value"}
        }
        self.mock_db_manager.does_brain_know_truth_of.return_value = True
        self.mock_db_manager.find_disease_for_error.return_value = ("disease_id_123", "LogicRot")

        verdict, data = self.judiciary.adjudicate(error_info)
        
        self.assertEqual(verdict, Verdict.KNOWLEDGEABLE_ERROR)
        self.assertEqual(data, {"disease_id": "disease_id_123", "disease_name": "LogicRot"})
        self.mock_db_manager.does_brain_know_truth_of.assert_called_once()
        self.mock_db_manager.find_disease_for_error.assert_called_once_with(error_info["type"], error_info["details"])

    def test_adjudicate_ignorant_error(self):
        """Test adjudication of an ignorant error."""
        error_info = {
            "type": "IGNORANT_ERROR",
            "details": {"subject": "new_topic"}
        }
        self.mock_db_manager.does_brain_know_truth_of.return_value = False

        verdict, data = self.judiciary.adjudicate(error_info)
        
        self.assertEqual(verdict, Verdict.IGNORANT_ERROR)
        self.assertEqual(data, error_info["details"])
        self.mock_db_manager.does_brain_know_truth_of.assert_called_once()
        self.mock_db_manager.find_disease_for_error.assert_not_called()

    def test_adjudicate_user_mismatch(self):
        """Test adjudication of a user mismatch error."""
        error_info = {
            "user_feedback": "negative"
        }
        self.mock_db_manager.does_brain_know_truth_of.return_value = False # Should not be called for user mismatch

        verdict, data = self.judiciary.adjudicate(error_info)
        
        self.assertEqual(verdict, Verdict.USER_MISMATCH)
        self.assertEqual(data, {})
        self.mock_db_manager.does_brain_know_truth_of.assert_not_called()
        self.mock_db_manager.find_disease_for_error.assert_not_called()

    def test_adjudicate_knowledgeable_error_no_disease_found(self):
        """Test knowledgeable error when no specific disease is found."""
        error_info = {
            "type": "KNOWLEDGEABLE_ERROR",
            "details": {"some_detail": "value"}
        }
        self.mock_db_manager.does_brain_know_truth_of.return_value = True
        self.mock_db_manager.find_disease_for_error.return_value = (None, None)

        verdict, data = self.judiciary.adjudicate(error_info)
        
        self.assertEqual(verdict, Verdict.KNOWLEDGEABLE_ERROR)
        self.assertEqual(data, {"disease_id": None, "disease_name": None})
        self.mock_db_manager.does_brain_know_truth_of.assert_called_once()
        self.mock_db_manager.find_disease_for_error.assert_called_once_with(error_info["type"], error_info["details"])

if __name__ == '__main__':
    unittest.main()


