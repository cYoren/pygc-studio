from __future__ import annotations
import numpy as np
from analysis._pygc_core import yule_walker, compute_transfer_function, granger_causality


def compute_gc(
    signals: np.ndarray,
    order: int,
    fs: float,
) -> dict:
    n_channels, n_timepoints = signals.shape

    min_timepoints = 10 * order * n_channels
    if n_timepoints < min_timepoints:
        raise ValueError(
            f"Insufficient data: {n_timepoints} timepoints < "
            f"10 * order({order}) * n_channels({n_channels}) = {min_timepoints}"
        )

    ar_coeffs, noise_cov = yule_walker(signals, order, maxlags=min(100, n_timepoints // 2))

    freq_axis = np.linspace(0, fs / 2, max(int(fs), 128) + 1)

    transfer_matrix, spectral_matrix = compute_transfer_function(
        ar_coeffs, noise_cov, freq_axis, fs
    )

    gc_matrix = np.zeros((n_channels, n_channels, len(freq_axis)))

    for i in range(n_channels):
        for j in range(i + 1, n_channels):
            S_pair = spectral_matrix[np.ix_([i, j], [i, j])]
            H_pair = transfer_matrix[np.ix_([i, j], [i, j])]
            SIG_pair = noise_cov[np.ix_([i, j], [i, j])]

            gc_i2j, gc_j2i, _ = granger_causality(S_pair, H_pair, SIG_pair)
            gc_matrix[j, i, :] = gc_i2j
            gc_matrix[i, j, :] = gc_j2i

    return {
        "freq": freq_axis,
        "gc": gc_matrix,
        "order_used": order,
    }
