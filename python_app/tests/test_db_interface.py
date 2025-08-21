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
        self.db_manager.requests = self.mock_requests # Ensure the DatabaseManager uses the mocked requests
        self.db_manager._execute_nlse_plan = MagicMock(return_value={
            'success': True,
            'atoms': [
                {'id': 'obj_uuid', 'label': 'Concept', 'properties': {'name': {'String': 'Man'}}},
                {'id': 'obj_uuid2', 'label': 'Concept', 'properties': {'name': {'String': 'Mortal'}}}
            ]
        })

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

    def test_learn_word(self):
        word = "test_word"
        self.db_manager.learn_word(word)
        self.mock_requests.post.assert_called_once()
        call_args = self.mock_requests.post.call_args[1]['json']
        self.assertEqual(call_args['steps'][0]['Write']['properties']['name']['String'], word)
        self.assertEqual(call_args['steps'][0]['Write']['label'], AtomType.Word.value)

    def test_label_concept(self):
        word = "test_word"
        concept = "test_concept"
        self.db_manager.name_to_uuid_cache["word:test_word"] = "mock_uuid_word"
        self.db_manager.label_concept(word, concept)
        self.mock_requests.post.assert_called_once()
        call_args = self.mock_requests.post.call_args[1]['json']
        self.assertEqual(call_args['steps'][0]['Write']['properties']['name']['String'], concept)
        self.assertEqual(call_args['steps'][0]['Write']['label'], AtomType.Concept.value)
        self.assertEqual(call_args['steps'][0]['Write']['embedded_relationships'][0]['rel_type'], RelationshipType.IS_A.value)

    def test_learn_fact(self):
        fact = StructuredTriple(subject="Socrates", relationship="IS_A", object="Man")
        self.db_manager.name_to_uuid_cache["concept:socrates"] = "mock_uuid_socrates"
        self.db_manager.name_to_uuid_cache["concept:man"] = "mock_uuid_man"
        mock_heart_orchestrator = MagicMock()
        mock_heart_orchestrator.get_current_hormonal_state.return_value = {"dopamine": 0.5}
        self.db_manager.learn_fact(fact, mock_heart_orchestrator)
        self.mock_requests.post.assert_called_once()
        call_args = self.mock_requests.post.call_args[1]['json']
        self.assertEqual(call_args['steps'][0]['Write']['properties']['name']['String'], fact.subject)
        self.assertEqual(call_args['steps'][0]['Write']['embedded_relationships'][0]['rel_type'], RelationshipType.IS_A.value)

    def test_query_fact(self):
        subject = "Socrates"
        relationship = "IS_A"
        mock_uuid = "mock_uuid_socrates"
        self.db_manager.name_to_uuid_cache["concept:socrates"] = mock_uuid
        
        # Mock the response from the logical engine for a query
        mock_response_data = {
            'success': True,
            'atoms': [
                {'id': 'obj_uuid', 'label': 'Concept', 'properties': {'name': {'String': 'Man'}}},
                {'id': 'obj_uuid2', 'label': 'Concept', 'properties': {'name': {'String': 'Mortal'}}}
            ]
        }
        self.mock_requests.post.return_value.json.return_value = mock_response_data

        results = self.db_manager.query_fact(subject, relationship)
        self.mock_requests.post.assert_called_once()
        call_args = self.mock_requests.post.call_args[1]['json']
        self.assertEqual(call_args['steps'][0]['Fetch']['id'], mock_uuid)
        self.assertEqual(call_args['steps'][1]['Traverse']['rel_type'], RelationshipType.IS_A.value)
        self.assertEqual(results, ['Man', 'Mortal'])

    def test_query_fact_no_results(self):
        subject = "NonExistent"
        relationship = "HAS_PROPERTY"
        mock_uuid = "mock_uuid_nonexistent"
        self.db_manager.name_to_uuid_cache["concept:nonexistent"] = mock_uuid

        mock_response_data = {
            'success': True,
            'atoms': []
        }
        self.mock_requests.post.return_value.json.return_value = mock_response_data

        results = self.db_manager.query_fact(subject, relationship)
        self.assertEqual(results, [])

    def test_query_fact_engine_failure(self):
        subject = "Socrates"
        relationship = "IS_A"
        mock_uuid = "mock_uuid_socrates"
        self.db_manager.name_to_uuid_cache["concept:socrates"] = mock_uuid

        mock_response_data = {
            'success': False,
            'message': 'Engine error'
        }
        self.mock_requests.post.return_value.json.return_value = mock_response_data

        with self.assertRaisesRegex(ServiceUnavailable, "NLSE plan 'query fact' failed: Engine error"):
            self.db_manager.query_fact(subject, relationship)
if __name__ == '__main__':
    unittest.main()

