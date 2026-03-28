from __future__ import annotations
import numpy as np


def validate_spike_train(
    spike_train: np.ndarray,
    dt: float = 0.1,
) -> dict:
    if spike_train.ndim != 2:
        raise ValueError(f"Expected 2D array (n_neurons, n_timepoints), got {spike_train.ndim}D")

    n_neurons, n_timepoints = spike_train.shape

    if n_neurons == 0:
        raise ValueError("Spike train has zero neurons")
    if n_timepoints == 0:
        raise ValueError("Spike train has zero timepoints (empty time window)")

    spike_counts = spike_train.sum(axis=1).astype(int)
    if spike_counts.sum() == 0:
        raise ValueError("No spikes found in any neuron")

    t_max_ms = n_timepoints * dt
    firing_rates_hz = spike_counts / (t_max_ms / 1000.0)

    return {
        "n_neurons": int(n_neurons),
        "n_timepoints": int(n_timepoints),
        "t_max_ms": float(t_max_ms),
        "spike_counts": spike_counts.tolist(),
        "firing_rates_hz": firing_rates_hz.tolist(),
        "total_spikes": int(spike_counts.sum()),
    }


def validate_gid_continuity(senders: np.ndarray) -> None:
    gids = np.unique(senders)
    expected = np.arange(gids.min(), gids.max() + 1)
    missing = np.setdiff1d(expected, gids)
    if len(missing) > 0:
        raise ValueError(
            f"Discontinuous neuron IDs: missing GIDs {missing.tolist()} "
            f"in range [{gids.min()}, {gids.max()}]"
        )


def validate_time_window(
    spike_train: np.ndarray,
    t_start_ms: float,
    t_end_ms: float,
    dt: float = 0.1,
) -> np.ndarray:
    if t_start_ms >= t_end_ms:
        raise ValueError(f"Invalid time window: t_start={t_start_ms} >= t_end={t_end_ms}")

    n_timepoints = spike_train.shape[1]
    t_max = n_timepoints * dt

    i_start = int(t_start_ms / dt)
    i_end = int(t_end_ms / dt)

    i_start = max(0, i_start)
    i_end = min(n_timepoints, i_end)

    if i_start >= i_end:
        raise ValueError(
            f"Time window [{t_start_ms}, {t_end_ms}] ms is outside data range [0, {t_max}] ms"
        )

    return spike_train[:, i_start:i_end]
