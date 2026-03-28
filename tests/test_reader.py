from __future__ import annotations
import tempfile
from pathlib import Path

import numpy as np
import h5py
import pytest
import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from loaders.nest_reader import read_dat, read_sonata_h5, read_dict, auto_read


@pytest.fixture
def synthetic_spikes():
    rng = np.random.default_rng(99)
    n_neurons = 4
    senders = []
    times = []
    for gid in range(1, n_neurons + 1):
        n_spk = rng.poisson(10)
        t = np.sort(rng.uniform(0, 100, n_spk))
        senders.append(np.full(n_spk, gid))
        times.append(t)
    return np.concatenate(senders), np.concatenate(times)


@pytest.fixture
def dat_file(synthetic_spikes, tmp_path):
    senders, times = synthetic_spikes
    path = tmp_path / "test.dat"
    with open(path, "w") as f:
        for s, t in zip(senders, times):
            f.write(f"{s} {t:.1f}\n")
    return path


@pytest.fixture
def h5_file(synthetic_spikes, tmp_path):
    senders, times = synthetic_spikes
    path = tmp_path / "test.h5"
    with h5py.File(path, "w") as hf:
        grp = hf.create_group("spikes")
        grp.create_dataset("gids", data=senders)
        grp.create_dataset("timestamps", data=times)
    return path


def test_read_dat_shape(dat_file):
    spike_train = read_dat(dat_file)
    assert spike_train.ndim == 2
    assert spike_train.shape[0] == 4


def test_read_dat_has_spikes(dat_file):
    spike_train = read_dat(dat_file)
    assert spike_train.sum() > 0


def test_read_h5_shape(h5_file):
    spike_train = read_sonata_h5(h5_file)
    assert spike_train.ndim == 2
    assert spike_train.shape[0] == 4


def test_read_h5_matches_dat(dat_file, h5_file):
    from_dat = read_dat(dat_file)
    from_h5 = read_sonata_h5(h5_file)
    assert from_dat.shape[0] == from_h5.shape[0]
    np.testing.assert_array_equal(from_dat.sum(axis=1), from_h5.sum(axis=1))


def test_read_dict(synthetic_spikes):
    senders, times = synthetic_spikes
    spike_train = read_dict({"senders": senders, "times": times})
    assert spike_train.ndim == 2
    assert spike_train.shape[0] == 4
    assert spike_train.sum() > 0


def test_auto_read_dat(dat_file):
    spike_train = auto_read(str(dat_file))
    assert spike_train.shape[0] == 4


def test_auto_read_h5(h5_file):
    spike_train = auto_read(str(h5_file))
    assert spike_train.shape[0] == 4


def test_auto_read_dict(synthetic_spikes):
    senders, times = synthetic_spikes
    spike_train = auto_read({"senders": senders, "times": times})
    assert spike_train.shape[0] == 4


def test_binary_values(dat_file):
    spike_train = read_dat(dat_file)
    unique_vals = np.unique(spike_train)
    assert set(unique_vals).issubset({0.0, 1.0})


def test_fixture_dat():
    fixture_path = Path(__file__).parent.parent / "fixtures" / "sample_10n_5000ms.dat"
    if fixture_path.exists():
        spike_train = read_dat(fixture_path)
        assert spike_train.shape[0] == 10
        assert spike_train.shape[1] > 0


def test_fixture_h5():
    fixture_path = Path(__file__).parent.parent / "fixtures" / "sample_10n_5000ms.h5"
    if fixture_path.exists():
        spike_train = read_sonata_h5(fixture_path)
        assert spike_train.shape[0] == 10
