from __future__ import annotations
import numpy as np
import pytest
import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from loaders.validators import validate_spike_train, validate_gid_continuity, validate_time_window


def test_valid_spike_train():
    spike_train = np.zeros((5, 1000))
    spike_train[0, 100] = 1
    spike_train[2, 500] = 1
    summary = validate_spike_train(spike_train)
    assert summary["n_neurons"] == 5
    assert summary["total_spikes"] == 2


def test_empty_neurons():
    spike_train = np.zeros((0, 100))
    with pytest.raises(ValueError, match="zero neurons"):
        validate_spike_train(spike_train)


def test_empty_timepoints():
    spike_train = np.zeros((5, 0))
    with pytest.raises(ValueError, match="zero timepoints"):
        validate_spike_train(spike_train)


def test_no_spikes():
    spike_train = np.zeros((5, 1000))
    with pytest.raises(ValueError, match="No spikes found"):
        validate_spike_train(spike_train)


def test_gid_continuity_valid():
    senders = np.array([1, 2, 3, 4, 1, 2, 3])
    validate_gid_continuity(senders)


def test_gid_continuity_gap():
    senders = np.array([1, 2, 5, 6])
    with pytest.raises(ValueError, match="Discontinuous"):
        validate_gid_continuity(senders)


def test_gid_continuity_single():
    senders = np.array([3, 3, 3])
    validate_gid_continuity(senders)


def test_time_window_valid():
    spike_train = np.zeros((3, 10000))
    spike_train[0, 5000] = 1
    windowed = validate_time_window(spike_train, 400, 600, dt=0.1)
    assert windowed.shape[1] == 2000
    assert windowed[0, 1000] == 1


def test_time_window_invalid_range():
    spike_train = np.zeros((3, 1000))
    with pytest.raises(ValueError, match="t_start"):
        validate_time_window(spike_train, 50, 30)


def test_time_window_outside_data():
    spike_train = np.zeros((3, 100))
    with pytest.raises(ValueError, match="outside data range"):
        validate_time_window(spike_train, 200, 300, dt=0.1)
