from backend.detection import _classify_liveness_signal, _liveness_sequence_status


def test_liveness_requires_confirmation_and_suppresses_duplicates():
    location = "test-sequence-camera"

    assert _liveness_sequence_status(location, False, now=0) == ("pending", 1)
    assert _liveness_sequence_status(location, False, now=1) == ("pending", 2)
    assert _liveness_sequence_status(location, False, now=2) == ("confirmed", 3)
    assert _liveness_sequence_status(location, False, now=3) == ("suppressed", 4)
    assert _liveness_sequence_status(location, True, now=4) == ("live", 0)
    assert _liveness_sequence_status(location, False, now=5) == ("pending", 1)


def test_low_confidence_spoof_signal_is_inconclusive_and_resets_sequence():
    location = "test-inconclusive-camera"

    assert _classify_liveness_signal(location, False, 0.95, now=0) == ("pending", 1)
    assert _classify_liveness_signal(location, False, 0.75, now=1) == ("inconclusive", 0)
    assert _classify_liveness_signal(location, False, 0.95, now=2) == ("pending", 1)
