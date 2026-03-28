from __future__ import annotations
import numpy as np
import h5py
from pathlib import Path
from typing import Union


def _bin_spikes(
    senders: np.ndarray,
    times: np.ndarray,
    dt: float = 0.1,
) -> np.ndarray:
    gids = np.unique(senders)
    n_neurons = len(gids)
    gid_to_idx = {int(g): i for i, g in enumerate(gids)}
    t_max = float(times.max())
    n_bins = int(np.ceil(t_max / dt)) + 1
    spike_train = np.zeros((n_neurons, n_bins), dtype=np.float64)
    bin_indices = (times / dt).astype(int)
    for sender, b in zip(senders, bin_indices):
        spike_train[gid_to_idx[int(sender)], b] = 1.0
    return spike_train


def read_dat(path: Union[str, Path], dt: float = 0.1) -> np.ndarray:
    raw = np.loadtxt(str(path))
    if raw.ndim != 2 or raw.shape[1] < 2:
        raise ValueError(f"Expected 2-column file, got shape {raw.shape}")
    senders = raw[:, 0].astype(int)
    times = raw[:, 1]
    return _bin_spikes(senders, times, dt)


def read_sonata_h5(path: Union[str, Path], dt: float = 0.1) -> np.ndarray:
    with h5py.File(str(path), "r") as hf:
        senders = hf["/spikes/gids"][:]
        times = hf["/spikes/timestamps"][:]
    return _bin_spikes(senders.astype(int), times.astype(float), dt)


def read_dict(
    spike_dict: dict[str, np.ndarray], dt: float = 0.1
) -> np.ndarray:
    senders = spike_dict["senders"]
    times = spike_dict["times"]
    return _bin_spikes(np.asarray(senders, dtype=int), np.asarray(times, dtype=float), dt)


def auto_read(source: Union[str, Path, dict], dt: float = 0.1) -> np.ndarray:
    if isinstance(source, dict):
        return read_dict(source, dt)
    path = Path(source)
    if path.suffix in (".h5", ".hdf5"):
        return read_sonata_h5(path, dt)
    return read_dat(path, dt)
