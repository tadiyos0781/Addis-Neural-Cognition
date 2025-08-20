import unittest
from unittest.mock import MagicMock, patch
import sys
import os
import uuid
import time

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from models import StructuredTriple, AtomType, RelationshipType, ExecutionMode, LearningType, \
                   FetchStep, FetchByTypeStep, FetchByContextStep, FetchBySignificanceStep, \
                   TraverseStep, WriteStep, ExecutionPlan, LabelEmotionRequest, DamageRequest, DiseaseRequest, MedicationRequest, \
                   SelfCorrectionRequest, ErrorRequest, DiseaseDefinition, DangerousCommandRequest, LearningRequest

class TestModels(unittest.TestCase):

    def test_learning_type_enum(self):
        self.assertEqual(LearningType.WORD.value, "WORD")
        self.assertEqual(LearningType.CONCEPT_LABELING.value, "CONCEPT_LABELING")
        self.assertEqual(LearningType.FACT.value, "FACT")

    def test_atom_type_enum(self):
        self.assertEqual(AtomType.Concept.value, "Concept")
        self.assertEqual(AtomType.Word.value, "Word")
        self.assertEqual(AtomType.MetaConcept.value, "MetaConcept")
        self.assertEqual(AtomType.DiseaseProtocol.value, "DiseaseProtocol")
        self.assertEqual(AtomType.Symptom.value, "Symptom")
        self.assertEqual(AtomType.Medication.value, "Medication")

    def test_relationship_type_enum(self):
        self.assertEqual(RelationshipType.IS_A.value, "IsA")
        self.assertEqual(RelationshipType.HAS_PROPERTY.value, "HasProperty")
        self.assertEqual(RelationshipType.IS_NOT_A.value, "IsNotA")
        self.assertEqual(RelationshipType.HAS_SYMPTOM.value, "HasSymptom")
        self.assertEqual(RelationshipType.IS_CURED_BY.value, "IsCuredBy")

    def test_execution_mode_enum(self):
        self.assertEqual(ExecutionMode.STANDARD.value, "Standard")
        self.assertEqual(ExecutionMode.HYPOTHETICAL.value, "Hypothetical")

    def test_structured_triple_to_neuro_atom_write_plan(self):
        triple = StructuredTriple(subject="Socrates", relationship="IS_A", object="Man")
        name_to_uuid_cache = {}
        emotional_state = {"joy": 0.5}
        plan_data = triple.to_neuro_atom_write_plan(name_to_uuid_cache, emotional_state)

        self.assertIn("steps", plan_data)
        self.assertEqual(len(plan_data["steps"]), 2)
        self.assertEqual(plan_data["mode"], ExecutionMode.STANDARD.value)

        # Check subject atom
        subject_atom_data = plan_data["steps"][0]["Write"]
        self.assertEqual(subject_atom_data["properties"]["name"]["String"], "Socrates")
        self.assertEqual(subject_atom_data["label"], AtomType.Concept.value)
        self.assertEqual(subject_atom_data["embedded_relationships"][0]["rel_type"], RelationshipType.IS_A.value)
        self.assertEqual(subject_atom_data["emotional_resonance"], emotional_state)

        # Check object atom
        object_atom_data = plan_data["steps"][1]["Write"]
        self.assertEqual(object_atom_data["properties"]["name"]["String"], "Man")
        self.assertEqual(object_atom_data["label"], AtomType.Concept.value)

        # Ensure UUIDs are generated and cached
        self.assertIn("concept:socrates", name_to_uuid_cache)
        self.assertIn("concept:man", name_to_uuid_cache)
        self.assertEqual(subject_atom_data["id"], name_to_uuid_cache["concept:socrates"])
        self.assertEqual(object_atom_data["id"], name_to_uuid_cache["concept:man"])

    def test_plan_step_fetch(self):
        step = FetchStep(Fetch={"id": str(uuid.uuid4()), "context_key": "my_context"})
        self.assertIsInstance(step, FetchStep)
        self.assertIn("id", step.Fetch)

    def test_plan_step_write(self):
        # Mock a NeuroAtom structure as it's not directly imported
        mock_neuro_atom_data = {
            "id": str(uuid.uuid4()),
            "label": AtomType.Word.value,
            "significance": 0.5,
            "access_timestamp": int(time.time()),
            "properties": {"value": {"String": "hello"}},
            "emotional_resonance": {},
            "embedded_relationships": []
        }
        step = WriteStep(Write=mock_neuro_atom_data)
        self.assertIsInstance(step, WriteStep)
        self.assertEqual(step.Write["label"], AtomType.Word.value)

    def test_execution_plan_model(self):
        # Mock NeuroAtom data for the plan
        mock_neuro_atom_data = {
            "id": str(uuid.uuid4()),
            "label": AtomType.Concept.value,
            "significance": 0.5,
            "access_timestamp": int(time.time()),
            "properties": {},
            "emotional_resonance": {},
            "embedded_relationships": []
        }
        plan = ExecutionPlan(
            steps=[
                FetchStep(Fetch={"id": str(uuid.uuid4()), "context_key": "c1"}),
                WriteStep(Write=mock_neuro_atom_data)
            ],
            mode=ExecutionMode.STANDARD
        )
        self.assertEqual(len(plan.steps), 2)
        self.assertEqual(plan.mode, ExecutionMode.STANDARD)

    def test_learning_request_model(self):
        req = LearningRequest(
            learning_type=LearningType.FACT,
            payload={
                "subject": "Test",
                "relationship": "IS_A",
                "object": "Concept"
            }
        )
        self.assertEqual(req.learning_type, LearningType.FACT)
        self.assertEqual(req.payload["subject"], "Test")

if __name__ == '__main__':
    unittest.main()


