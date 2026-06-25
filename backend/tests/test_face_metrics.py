import numpy as np

from backend.ml.evaluate import calculate_metrics, recommend_threshold


def test_verification_metrics_and_threshold_selection():
    genuine = np.array([0.98, 0.92, 0.88, 0.75])
    impostor = np.array([0.65, 0.42, 0.31, 0.12])
    metrics = calculate_metrics(genuine, impostor, threshold=0.70)
    assert metrics["far"] == 0.0
    assert metrics["frr"] == 0.0
    assert metrics["accuracy"] == 1.0

    recommendation = recommend_threshold(genuine, impostor)
    assert 0.65 < recommendation["threshold"] <= 0.75
    assert recommendation["far"] == 0.0
    assert recommendation["frr"] == 0.0
