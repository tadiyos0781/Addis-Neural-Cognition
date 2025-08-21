
import logging
from typing import List
from models import StructuredTriple
from db_interface import db_manager
from truth_recognizer import TruthRecognizer

logger = logging.getLogger(__name__)

class CognitiveSynthesisEngine:
    """
    Transforms raw text into validated, interconnected knowledge for the NLSE.
    This is the "thinking" part of the learning process.
    """
    def __init__(self, db_manager, truth_recognizer):
        self.db_manager = db_manager
        self.truth_recognizer = truth_recognizer
        logger.info("Cognitive Synthesis Engine initialized.")
        # In the future, you might load more advanced NLP models here.

    def process_text(self, text: str) -> List[StructuredTriple]:
        """
        The main pipeline for processing raw text.
        """
        # Step 1: Deep Proposition Extraction (Placeholder)
        # Replace this with a more sophisticated NLP process later.
        # For now, we can simulate it to build the rest of the logic.
        propositions = self._extract_propositions(text)
        logger.info(f"CSE: Extracted {len(propositions)} initial propositions.")

        # Step 2: Knowledge Reconciliation
        validated_triples = self._reconcile_knowledge(propositions)
        logger.info(f"CSE: Reconciled knowledge, resulting in {len(validated_triples)} validated triples to learn.")

        # Learn validated triples via the DatabaseManager
        for triple in validated_triples:
            self.db_manager.learn_fact(triple)

        return validated_triples

    def _extract_propositions(self, text: str) -> List[StructuredTriple]:
        # This is a placeholder. You would replace this with a more advanced
        # NLP model for semantic role labeling, etc.
        # For now, it can just be a simple wrapper around the old logic.

        return self.truth_recognizer.text_to_triples(text)
    def _reconcile_knowledge(self, propositions: List[StructuredTriple]) -> List[StructuredTriple]:
        final_triples_to_learn = []
        for prop in propositions:
            # Contradiction Check
            # This is a simplified query. A real implementation would be more complex.
            existing_knowledge = self.db_manager.query_fact(subject=prop.subject, relationship_type="IS_NOT_A")
            
            is_contradicted = any(obj == prop.object for obj in existing_knowledge)

            if is_contradicted:
                logger.warning(f"CSE: Contradiction detected for proposition: {prop}. Discarding.")
                # Here you could also trigger a "cognitive_dissonance" event in the Heart.
                continue
            
            # If not contradicted, add it to the list of facts to learn.
            # Future logic for reinforcement and inference would go here.
            final_triples_to_learn.append(prop)
            logger.info(f"CSE: No contradiction found for proposition: {prop}.")
        return final_triples_to_learn

