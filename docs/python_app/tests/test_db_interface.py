import unittest
from unittest.mock import MagicMock, patch
import sys
import os

# Add the project root to the Python path to allow imports from other modules
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from db_interface import DatabaseManager
from models import StructuredTriple, AtomType, RelationshipType, ExecutionMode
from neo4j.exceptions import ServiceUnavailable

class TestDatabaseManager(unittest.TestCase):

    @patch('db_interface.GraphDatabase')
    @patch('db_interface.redis.Redis')
    @patch('db_interface.requests')
    def setUp(self, mock_requests, mock_redis, mock_graph_database):
        # Mock Neo4j driver and session
        self.mock_neo4j_driver = MagicMock()
        mock_graph_database.driver.return_value = self.mock_neo4j_driver
        self.mock_neo4j_session = MagicMock()
        self.mock_neo4j_driver.session.return_value.__enter__.return_value = self.mock_neo4j_session

        # Mock Redis client
        self.mock_redis_client = MagicMock()
        mock_redis.return_value = self.mock_redis_client
        self.mock_redis_client.ping.return_value = True

        # Mock requests for NLSE interaction
        self.mock_requests = mock_requests
        mock_response = MagicMock()
        mock_response.json.return_value = {'success': True, 'atoms': []}
        mock_response.raise_for_status.return_value = None
        self.mock_requests.post.return_value = mock_response

        self.db_manager = DatabaseManager()
        self.db_manager.name_to_uuid_cache = {}

    def test_init_connections(self):
        # The connections are established in the setUp method, so we just need to assert the calls.
        self.assertIsNotNone(self.db_manager.neo4j_driver)
        self.assertIsNotNone(self.db_manager.redis_client)
        # self.mock_neo4j_driver.verify_connectivity.assert_called_once()
        self.mock_redis_client.ping.assert_called_once()

    def test_ping_databases(self):
        status = self.db_manager.ping_databases()
        self.assertEqual(status['neo4j'], 'connected')
        self.assertEqual(status['redis'], 'connected')

    @patch("db_interface.DatabaseManager._execute_nlse_plan")
    def test_learn_word(self, mock_execute_nlse_plan):
        word = "test_word"
        self.db_manager.learn_word(word)
        mock_execute_nlse_plan.assert_called_once()
    @patch("db_interface.DatabaseManager._execute_nlse_plan")
    def test_label_concept(self, mock_execute_nlse_plan):
        word = "test_word"
        concept = "test_concept"
        self.db_manager.name_to_uuid_cache["word:test_word"] = "mock_uuid_word"
        self.db_manager.label_concept(word, concept)
        mock_execute_nlse_plan.assert_called_once()
    @patch("db_interface.DatabaseManager._execute_nlse_plan")
    def test_learn_fact(self, mock_execute_nlse_plan):
        fact = StructuredTriple(subject="Socrates", relationship="IS_A", object="Man")
        self.db_manager.name_to_uuid_cache["concept:socrates"] = "mock_uuid_socrates"
        self.db_manager.name_to_uuid_cache["concept:man"] = "mock_uuid_man"
        mock_heart_orchestrator = MagicMock()
        mock_heart_orchestrator.get_current_hormonal_state.return_value = {"dopamine": 0.5}
        self.db_manager.learn_fact(fact, mock_heart_orchestrator)
        mock_execute_nlse_plan.assert_called_once()
    @patch("db_interface.DatabaseManager._execute_nlse_plan")
    def test_query_fact(self, mock_execute_nlse_plan):
        subject = "Socrates"
        relationship = "IS_A"
        mock_uuid = "mock_uuid_socrates"
        self.db_manager.name_to_uuid_cache["concept:socrates"] = mock_uuid
        
        # Mock the response from the logical engine for a query
        mock_execute_nlse_plan.return_value = {
            'success': True,
            'atoms': [
                {'id': 'obj_uuid', 'label': 'Concept', 'properties': {'name': {'String': 'Man'}}},
                {'id': 'obj_uuid2', 'label': 'Concept', 'properties': {'name': {'String': 'Mortal'}}}
            ]
        }

        results = self.db_manager.query_fact(subject, relationship)
        mock_execute_nlse_plan.assert_called_once()
        self.assertEqual(results, ['Man', 'Mortal'])
    @patch("db_interface.DatabaseManager._execute_nlse_plan")
    def test_query_fact_no_results(self, mock_execute_nlse_plan):
        subject = "NonExistent"
        relationship = "HAS_PROPERTY"
        mock_uuid = "mock_uuid_nonexistent"
        self.db_manager.name_to_uuid_cache["concept:nonexistent"] = mock_uuid

        mock_execute_nlse_plan.return_value = {
            'success': True,
            'atoms': []
        }

        results = self.db_manager.query_fact(subject, relationship)
        mock_execute_nlse_plan.assert_called_once()
        self.assertEqual(results, [])

    @patch("db_interface.DatabaseManager._execute_nlse_plan")
    def test_query_fact_engine_failure(self, mock_execute_nlse_plan):
        subject = "Socrates"
        relationship = "IS_A"
        mock_uuid = "mock_uuid_socrates"
        self.db_manager.name_to_uuid_cache["concept:socrates"] = mock_uuid

        mock_execute_nlse_plan.side_effect = ServiceUnavailable("NLSE plan 'query fact' failed: Engine error")

        with self.assertRaisesRegex(ServiceUnavailable, "NLSE plan 'query fact' failed: Engine error"):
            self.db_manager.query_fact(subject, relationship)
if __name__ == '__main__':
    unittest.main()

