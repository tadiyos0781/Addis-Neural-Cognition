import pytest
from unittest.mock import MagicMock, patch
import sys
import os
import json

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from heart.crystallizer import EmotionCrystallizer
from db_interface import DatabaseManager

@pytest.fixture
def mock_db_manager():
    mock_db_manager = MagicMock(spec=DatabaseManager)
    mock_db_manager.redis_client = MagicMock()
    mock_db_manager.save_emotion_prototype = MagicMock()
    return mock_db_manager
@pytest.fixture
def crystallizer(mock_db_manager):
    return EmotionCrystallizer(db_manager_instance=mock_db_manager)

class TestEmotionCrystallizer:

    def test_fetch_illusions(self, crystallizer, mock_db_manager):
        """Test fetching illusions from Redis."""
        mock_illusions = [
            json.dumps({"timestamp": 1, "hormones": {"cortisol": 0.1}, "physio": {"heart_rate": 70}, "physio_state_signature": {"key1": 0.1, "key2": 0.2}}),
            json.dumps({"timestamp": 2, "hormones": {"cortisol": 0.2}, "physio": {"heart_rate": 75}, "physio_state_signature": {"key1": 0.3, "key2": 0.4}})
        ]
        mock_db_manager.redis_client.rpop.side_effect = mock_illusions + [None]

        illusions = crystallizer.fetch_unlabeled_illusions()
        assert len(illusions) == 2
        assert illusions[0]["hormones"]["cortisol"] == 0.1
        assert mock_db_manager.redis_client.rpop.call_count == 3 # 2 illusions + 1 None

    @patch('heart.crystallizer.DBSCAN')
    def test_cluster_illusions(self, MockDBSCAN, crystallizer):
        """Test clustering illusions."""
        mock_dbscan_instance = MockDBSCAN.return_value
        mock_dbscan_instance.fit_predict.return_value = [0, 0, 0, 0, 0, 0, 0] # Simulating one cluster of size 7

        illusions = [
            {"timestamp": 1, "hormones": {"cortisol": 0.1}, "physio": {"heart_rate": 70}, "physio_state_signature": {"key1": 0.1, "key2": 0.2}},
            {"timestamp": 2, "hormones": {"cortisol": 0.15}, "physio": {"heart_rate": 72}, "physio_state_signature": {"key1": 0.1, "key2": 0.2}},
            {"timestamp": 3, "hormones": {"dopamine": 0.8}, "physio": {"heart_rate": 90}, "physio_state_signature": {"key1": 0.8, "key2": 0.9}},
            {"timestamp": 4, "hormones": {"dopamine": 0.75}, "physio": {"heart_rate": 88}, "physio_state_signature": {"key1": 0.8, "key2": 0.9}},
            {"timestamp": 5, "hormones": {"cortisol": 0.9}, "physio": {"heart_rate": 120}, "physio_state_signature": {"key1": 0.5, "key2": 0.5}}
        ]

        clusters = crystallizer._cluster_illusions(illusions)
        assert len(clusters) == 2 # Expecting 2 actual clusters
        assert len(clusters[0]) == 2 # Two illusions in cluster 0
        assert len(clusters[1]) == 2 # Two illusions in cluster 1

    def test_crystallize_emotions_no_illusions(self, crystallizer, mock_db_manager):
        """Test crystallizing emotions with no illusions available."""
        mock_db_manager.redis_client.rpop.side_effect = [None]
        prototypes = crystallizer.run()
        assert len(prototypes) == 0
        mock_db_manager.redis_client.rpop.assert_called_once()

    @patch("heart.crystallizer.DBSCAN")
    def test_crystallize_emotions_with_illusions(self, MockDBSCAN, crystallizer, mock_db_manager):
        """Test end-to-end emotion crystallization."""
        mock_illusions_raw = [
            json.dumps({"timestamp": 1, "hormones": {"cortisol": 0.1}, "physio": {"heart_rate": 70}, "physio_state_signature": {"key1": 0.1, "key2": 0.2}, "event": "test_event_1"}),
            json.dumps({"timestamp": 2, "hormones": {"cortisol": 0.15}, "physio": {"heart_rate": 72}, "physio_state_signature": {"key1": 0.3, "key2": 0.4}, "event": "test_event_2"}),
            json.dumps({"timestamp": 3, "hormones": {"dopamine": 0.8}, "physio": {"heart_rate": 90}, "physio_state_signature": {"key1": 0.5, "key2": 0.6}, "event": "test_event_3"}),
            json.dumps({"timestamp": 4, "hormones": {"dopamine": 0.75}, "physio": {"heart_rate": 88}, "physio_state_signature": {"key1": 0.7, "key2": 0.8}, "event": "test_event_4"}),
            json.dumps({"timestamp": 5, "hormones": {"cortisol": 0.9}, "physio": {"heart_rate": 120}, "physio_state_signature": {"key1": 0.9, "key2": 0.1}, "event": "test_event_5"}),
            json.dumps({"timestamp": 6, "hormones": {"cortisol": 0.1}, "physio": {"heart_rate": 70}, "physio_state_signature": {"key1": 0.1, "key2": 0.2}, "event": "test_event_6"}),
            json.dumps({"timestamp": 7, "hormones": {"cortisol": 0.15}, "physio": {"heart_rate": 72}, "physio_state_signature": {"key1": 0.3, "key2": 0.4}, "event": "test_event_7"})
        ]
        mock_db_manager.redis_client.rpop.side_effect = mock_illusions_raw + [None]

        mock_dbscan_instance = MockDBSCAN.return_value
        mock_dbscan_instance.fit_predict.return_value = [0, 0, 0, 0, 0, 0, 0] # Simulating one cluster of size 7

        prototypes = crystallizer.run()
        assert len(prototypes) == 1
        assert mock_db_manager.redis_client.rpop.call_count == len(mock_illusions_raw) + 1
        mock_db_manager.save_emotion_prototype.assert_called_once() # Check if save_emotion_prototype was called once
        MockDBSCAN.assert_called_once()

