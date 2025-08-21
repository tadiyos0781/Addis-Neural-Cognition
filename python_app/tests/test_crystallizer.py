import unittest
from unittest.mock import MagicMock, patch
import sys
import os
import json

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from heart.crystallizer import EmotionCrystallizer

class TestEmotionCrystallizer(unittest.TestCase):

    def setUp(self):
        self.mock_db_manager = MagicMock()
        self.crystallizer = EmotionCrystallizer(db_manager_instance=self.mock_db_manager)
    def test_fetch_illusions(self):
        """Test fetching illusions from Redis."""
        mock_illusions = [
            json.dumps({"timestamp": 1, "hormones": {"cortisol": 0.1}, "physio": {"heart_rate": 70}, "physio_state_signature": {"key1": 0.1, "key2": 0.2}}),
            json.dumps({"timestamp": 2, "hormones": {"cortisol": 0.2}, "physio": {"heart_rate": 75}, "physio_state_signature": {"key1": 0.3, "key2": 0.4}})
        ]
        self.mock_db_manager.redis_client.rpop.side_effect = mock_illusions + [None]

        illusions = self.crystallizer.fetch_unlabeled_illusions()
        self.assertEqual(len(illusions), 2)
        self.assertEqual(illusions[0]["hormones"]["cortisol"], 0.1)
        self.assertEqual(self.mock_db_manager.redis_client.rpop.call_count, 3) # 2 illusions + 1 None


    @patch('heart.crystallizer.DBSCAN')
    def test_cluster_illusions(self, MockDBSCAN):
        """Test clustering illusions."""
        mock_dbscan_instance = MockDBSCAN.return_value
        mock_dbscan_instance.fit_predict.return_value = [0, 0, 1, 1, -1] # Simulating 2 clusters and 1 noise cluster

        illusions = [
            {"timestamp": 1, "hormones": {"cortisol": 0.1}, "physio": {"heart_rate": 70}, "physio_state_signature": {"key1": 0.1, "key2": 0.2}},
            {"timestamp": 2, "hormones": {"cortisol": 0.15}, "physio": {"heart_rate": 72}, "physio_state_signature": {"key1": 0.1, "key2": 0.2}},
            {"timestamp": 3, "hormones": {"dopamine": 0.8}, "physio": {"heart_rate": 90}, "physio_state_signature": {"key1": 0.8, "key2": 0.9}},
            {"timestamp": 4, "hormones": {"dopamine": 0.75}, "physio": {"heart_rate": 88}, "physio_state_signature": {"key1": 0.8, "key2": 0.9}},
            {"timestamp": 5, "hormones": {"cortisol": 0.9}, "physio": {"heart_rate": 120}, "physio_state_signature": {"key1": 0.5, "key2": 0.5}}
        ]

        clusters = self.crystallizer._cluster_illusions(illusions)
        self.assertEqual(len(clusters), 2) # Expecting 2 actual clusters
        self.assertIsInstance(clusters[0], list)
        self.assertIsInstance(clusters[1], list)
        MockDBSCAN.assert_called_once()

    def test_crystallize_emotions_no_illusions(self):
        """Test crystallizing emotions with no illusions available."""
        self.mock_db_manager.redis_client.rpop.side_effect = [None]
        prototypes = self.crystallizer.run()
        self.assertEqual(len(prototypes), 0)
        self.mock_db_manager.redis_client.rpop.assert_called_once()
    @patch("heart.crystallizer.DBSCAN")
    def test_crystallize_emotions_with_illusions(self, MockDBSCAN):
        """Test end-to-end emotion crystallization."""
        mock_illusions_raw = [
            json.dumps({"timestamp": 1, "hormones": {"cortisol": 0.1}, "physio": {"heart_rate": 70}, "physio_state_signature": {"key1": 0.1, "key2": 0.2}, "event": "test_event_1"}),
            json.dumps({"timestamp": 2, "hormones": {"cortisol": 0.15}, "physio": {"heart_rate": 72}, "physio_state_signature": {"key1": 0.3, "key2": 0.4}, "event": "test_event_2"}),
            json.dumps({"timestamp": 3, "hormones": {"dopamine": 0.8}, "physio": {"heart_rate": 90}, "physio_state_signature": {"key1": 0.5, "key2": 0.6}, "event": "test_event_3"})
        ]
        self.mock_db_manager.redis_client.rpop.side_effect = mock_illusions_raw + [None]

        mock_dbscan_instance = MockDBSCAN.return_value
        mock_dbscan_instance.fit_predict.return_value = [0, 0, 0, 0, 0, 1, 1, 1, 1, 1] # Two clusters, each meeting threshold

        prototypes = self.crystallizer.run()
        self.assertEqual(len(prototypes), 2) # Expecting two prototypes
        self.assertIn("prototype_id", prototypes[0])
        self.assertIn("representative_illusion", prototypes[0])
        self.assertIn("member_count", prototypes[0])
        self.assertEqual(self.mock_db_manager.redis_client.rpop.call_count, len(mock_illusions_raw) + 1)
        self.mock_db_manager.save_emotion_prototype.assert_called() # Check if save_emotion_prototype was called
        MockDBSCAN.assert_called_once()

if __name__ == '__main__':
    unittest.main()

