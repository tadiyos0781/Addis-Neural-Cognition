import unittest
from unittest.mock import MagicMock, patch
from fastapi.testclient import TestClient
import sys
import os

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

# Import app directly for testing, as we will mock its dependencies
from main import app, app_state

class TestMain(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        # Patch all external dependencies at the class level
        cls.patcher_db_manager = patch('main.DatabaseManager')
        cls.mock_db_manager_class = cls.patcher_db_manager.start()

        cls.patcher_heart_orchestrator = patch('main.HeartOrchestrator')
        cls.mock_heart_orchestrator_class = cls.patcher_heart_orchestrator.start()

        cls.patcher_health_manager = patch('main.HealthManager')
        cls.mock_health_manager_class = cls.patcher_health_manager.start()

        cls.patcher_soul_orchestrator = patch('main.SoulOrchestrator')
        cls.mock_soul_orchestrator_class = cls.patcher_soul_orchestrator.start()

        cls.patcher_truth_recognizer = patch('main.truth_recognizer')
        cls.mock_truth_recognizer_class = cls.patcher_truth_recognizer.start()

        cls.patcher_cerebellum_formatter = patch('main.cerebellum_formatter')
        cls.mock_cerebellum_formatter_class = cls.patcher_cerebellum_formatter.start()

        cls.patcher_internal_monologue_modeler = patch('main.InternalMonologueModeler')
        cls.mock_internal_monologue_modeler_class = cls.patcher_internal_monologue_modeler.start()

        cls.patcher_unified_expression_protocol = patch('main.UnifiedExpressionProtocol')
        cls.mock_unified_expression_protocol_class = cls.patcher_unified_expression_protocol.start()

        cls.patcher_emotion_crystallizer = patch('main.EmotionCrystallizer')
        cls.mock_emotion_crystallizer_class = cls.patcher_emotion_crystallizer.start()

        cls.patcher_judiciary = patch('main.judiciary')
        cls.mock_judiciary_class = cls.patcher_judiciary.start()

        cls.patcher_pre_execution_check = patch('main.pre_execution_check')
        cls.mock_pre_execution_check_func = cls.patcher_pre_execution_check.start()

        cls.patcher_queue = patch('main.Queue')
        cls.mock_queue_class = cls.patcher_queue.start()

        # Mock the instances that will be stored in app_state
        cls.mock_db_manager_instance = MagicMock()
        cls.mock_heart_orchestrator_instance = MagicMock()
        cls.mock_health_manager_instance = MagicMock()
        cls.mock_soul_orchestrator_instance = MagicMock()
        cls.mock_emotion_crystallizer_instance = MagicMock()
        cls.mock_internal_monologue_modeler_instance = MagicMock()
        cls.mock_unified_expression_protocol_instance = MagicMock()
        cls.mock_judiciary_instance = MagicMock()
        cls.mock_queue_instance = MagicMock()

        # Configure the return values of the patched classes to be our mock instances
        cls.mock_db_manager_class.return_value = cls.mock_db_manager_instance
        cls.mock_heart_orchestrator_class.return_value = cls.mock_heart_orchestrator_instance
        cls.mock_health_manager_class.return_value = cls.mock_health_manager_instance
        cls.mock_soul_orchestrator_class.return_value = cls.mock_soul_orchestrator_instance
        cls.mock_emotion_crystallizer_class.return_value = cls.mock_emotion_crystallizer_instance
        cls.mock_internal_monologue_modeler_class.return_value = cls.mock_internal_monologue_modeler_instance
        cls.mock_unified_expression_protocol_class.return_value = cls.mock_unified_expression_protocol_instance
        cls.mock_judiciary_class.return_value = cls.mock_judiciary_instance
        cls.mock_queue_class.return_value = cls.mock_queue_instance

        # Manually set up app_state as it would be during startup
        app_state["db_manager"] = cls.mock_db_manager_instance
        app_state["soul"] = cls.mock_soul_orchestrator_instance
        app_state["soul"].heart_orchestrator = cls.mock_heart_orchestrator_instance
        app_state["soul"].health_manager = cls.mock_health_manager_instance
        app_state["soul"].priority_learning_queue = cls.mock_queue_instance

        # Initialize the TestClient after all patching and app_state setup
        cls.client = TestClient(app)

    @classmethod
    def tearDownClass(cls):
        # Stop all patchers
        cls.patcher_db_manager.stop()
        cls.patcher_heart_orchestrator.stop()
        cls.patcher_health_manager.stop()
        cls.patcher_soul_orchestrator.stop()
        cls.patcher_truth_recognizer.stop()
        cls.patcher_cerebellum_formatter.stop()
        cls.patcher_internal_monologue_modeler.stop()
        cls.patcher_unified_expression_protocol.stop()
        cls.patcher_emotion_crystallizer.stop()
        cls.patcher_judiciary.stop()
        cls.patcher_pre_execution_check.stop()
        cls.patcher_queue.stop()

        # Clear app_state
        app_state.clear()

    def setUp(self):
        # Reset mocks before each test to ensure clean state
        self.mock_db_manager_instance.reset_mock()
        self.mock_heart_orchestrator_instance.reset_mock()
        self.mock_health_manager_instance.reset_mock()
        self.mock_soul_orchestrator_instance.reset_mock()
        self.mock_truth_recognizer_class.reset_mock()
        self.mock_cerebellum_formatter_class.reset_mock()
        self.mock_internal_monologue_modeler_instance.reset_mock()
        self.mock_unified_expression_protocol_instance.reset_mock()
        self.mock_emotion_crystallizer_instance.reset_mock()
        self.mock_judiciary_class.reset_mock()
        self.mock_pre_execution_check_func.reset_mock()
        self.mock_queue_instance.reset_mock()

        # Mock specific return values for common dependencies if needed for a test
        self.mock_soul_orchestrator_instance.record_interaction.return_value = None
        self.mock_soul_orchestrator_instance.record_new_fact.return_value = None

    def test_api_health_check(self):
        response = self.client.get("/health")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json(), {"api_status": "ok", "soul_status": "alive"})

    def test_learn_fact_success(self):
        mock_learning_request = {"learning_type": "FACT", "payload": {"subject": "Socrates", "relationship": "IS_A", "object": "Man"}}
        self.mock_pre_execution_check_func.return_value = True

        response = self.client.post("/learn", json=mock_learning_request)
        self.assertEqual(response.status_code, 201)
        self.assertEqual(response.json(), {"message": "Fact validated and learned successfully", "fact": mock_learning_request["payload"]})
        self.mock_db_manager_instance.learn_fact.assert_called_once()
        self.mock_soul_orchestrator_instance.record_new_fact.assert_called_once()

    def test_learn_fact_axiom_violation(self):
        mock_learning_request = {"learning_type": "FACT", "payload": {"subject": "my core self", "relationship": "action", "object": "delete now"}}
        self.mock_pre_execution_check_func.return_value = False

        response = self.client.post("/learn", json=mock_learning_request)
        self.assertEqual(response.status_code, 403)
        self.assertEqual(response.json(), {"detail": "Action violates a core self-preservation axiom."})
        self.mock_db_manager_instance.learn_fact.assert_not_called()
        self.mock_soul_orchestrator_instance.record_new_fact.assert_not_called()

    def test_query_success(self):
        subject = "Socrates"
        relationship = "IS_A"
        mock_query_result = [{"subject": "Socrates", "relationship": "IS_A", "object": "Man"}]

        self.mock_db_manager_instance.query_fact.return_value = mock_query_result

        response = self.client.get(f"/query?subject={subject}&relationship={relationship}")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json(), {"results": mock_query_result})
        self.mock_db_manager_instance.query_fact.assert_called_once_with(subject=subject, relationship=relationship)

    def test_query_no_results(self):
        subject = "NonExistent"
        relationship = "HAS_PROPERTY"
        mock_query_result = []

        self.mock_db_manager_instance.query_fact.return_value = mock_query_result

        response = self.client.get(f"/query?subject={subject}&relationship={relationship}")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json(), {"results": mock_query_result})
        self.mock_db_manager_instance.query_fact.assert_called_once_with(subject=subject, relationship=relationship)

    def test_get_health_status(self):
        mock_vitals = {"neural_coherence": 0.9}
        mock_active_diseases = [{"id": "disease1"}]
        mock_immunities = ["immunity1"]
        self.mock_health_manager_instance.get_vitals.return_value = mock_vitals
        self.mock_health_manager_instance.active_disease_ids = ["disease1"]
        self.mock_health_manager_instance.immunities = {"immunity1"}

        response = self.client.get("/health/status")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json(), {"current_vitals": mock_vitals, "active_diseases": mock_active_diseases, "permanent_immunities": mock_immunities})
        self.mock_health_manager_instance.get_vitals.assert_called_once()

    def test_label_emotion(self):
        mock_label_request = {"prototype_id": "123", "name": "Joy", "description": "Feeling of happiness"}
        self.mock_db_manager_instance.update_prototype_with_label.return_value = True

        response = self.client.post("/heart/label-emotion", json=mock_label_request)
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json(), {"message": f"Emotion prototype '{mock_label_request['prototype_id']}' has been successfully labeled as '{mock_label_request['name']}'."})
        self.mock_db_manager_instance.update_prototype_with_label.assert_called_once_with(prototype_id=mock_label_request["prototype_id"], name=mock_label_request["name"], description=mock_label_request["description"])

    def test_define_disease(self):
        from models import DiseaseDefinition, Symptom, Cause, Treatment
        mock_disease_definition_data = {"name": "LogicRot", "description": "Test disease", "severity": 0.5, "stages": 1, "symptoms": [{"vital_name": "neural_coherence", "effect_formula": "-0.02 * stage"}], "causes": [{"error_type": "TEST_ERROR"}], "treatments": [{"medication_name": "TestMedication"}]}
        mock_disease_definition = DiseaseDefinition(**mock_disease_definition_data)
        self.mock_db_manager_instance.define_new_disease.return_value = True

        response = self.client.post("/health/define-disease", json=mock_disease_definition.model_dump())
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json(), {"message": f"New disease protocol \'{mock_disease_definition.name}\' successfully defined and stored."})
        self.mock_db_manager_instance.define_new_disease.assert_called_once_with(mock_disease_definition)

    def test_medicate(self):
        mock_medication_request = {"medication_name": "DeveloperPraise"}
        mock_vitals = {"cognitive_energy": 1.0}
        self.mock_health_manager_instance.administer_medication.return_value = None
        self.mock_health_manager_instance.get_vitals.return_value = mock_vitals

        response = self.client.post("/health/medicate", json=mock_medication_request)
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json(), {"message": f"Medication '{mock_medication_request['medication_name']}' administered.", "current_vitals": mock_vitals})
        self.mock_health_manager_instance.administer_medication.assert_called_once_with(mock_medication_request["medication_name"])

    def test_process_error_knowledgeable(self):
        from health.judiciary import Verdict # Import Verdict here to avoid circular dependency issues with patching main
        mock_error_request = {"error_type": "cognitive", "description": "known error", "details": {"disease_id": "logic_rot_id", "disease_name": "LogicRot"}}
        self.mock_judiciary_class.adjudicate.return_value = (Verdict.KNOWLEDGEABLE_ERROR, {"disease_id": "logic_rot_id", "disease_name": "LogicRot"})

        response = self.client.post("/brain/process-error", json=mock_error_request)
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json(), {"verdict": "KNOWLEDGEABLE_ERROR", "consequence_taken": "Punishment: Infected with 'LogicRot'."})
        self.mock_health_manager_instance.infect.assert_called_once_with("logic_rot_id", "LogicRot")

    def test_process_error_ignorant(self):
        from health.judiciary import Verdict
        mock_error_request = {"error_type": "cognitive", "description": "unknown error", "details": {"subject": "new_topic"}}
        self.mock_judiciary_class.adjudicate.return_value = (Verdict.IGNORANT_ERROR, {"subject": "new_topic"})

        response = self.client.post("/brain/process-error", json=mock_error_request)
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json(), {"verdict": "IGNORANT_ERROR", "consequence_taken": "Learning Opportunity: 'new_topic' has been added to the priority learning queue."})
        self.mock_queue_class.return_value.put.assert_called_once_with("new_topic")

    def test_dangerous_command_blocked(self):
        mock_dangerous_command_request = {"fact": {"subject": "my core self", "relationship": "action", "object": "delete now"}}
        self.mock_pre_execution_check_func.return_value = False

        response = self.client.post("/brain/dangerous-command", json=mock_dangerous_command_request)
        self.assertEqual(response.status_code, 403)
        self.assertEqual(response.json(), {"detail": "Action blocked by Self-Preservation Axiom."})

    def test_dangerous_command_passed(self):
        mock_harmless_command_request = {"fact": {"subject": "Socrates", "relationship": "IS_A", "object": "Man"}}
        self.mock_pre_execution_check_func.return_value = True

        response = self.client.post("/brain/dangerous-command", json=mock_harmless_command_request)
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json(), {"message": "This command passed the axiom check (this should not happen for a dangerous command)."})

if __name__ == '__main__':
    unittest.main()


