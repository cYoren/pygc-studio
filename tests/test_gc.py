from __future__ import annotations
import numpy as np
import pytest
import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from analysis.gc import compute_gc
from analysis.order_select import select_order


def generate_var2_process(n_timepoints: int = 5000, seed: int = 42) -> np.ndarray:
    """
    Standard VAR(2) with asymmetric coupling: X drives Y more than Y drives X.
    Coefficients from pyGC README-style example.
    """
    rng = np.random.default_rng(seed)
    x = np.zeros(n_timepoints)
    y = np.zeros(n_timepoints)
    noise_x = rng.normal(0, 1, n_timepoints)
    noise_y = rng.normal(0, 1, n_timepoints)

    for t in range(2, n_timepoints):
        x[t] = 0.55 * x[t - 1] - 0.8 * x[t - 2] + noise_x[t]
        y[t] = 0.55 * y[t - 1] - 0.8 * y[t - 2] + 0.6 * x[t - 1] - 0.3 * x[t - 2] + noise_y[t]

    return np.vstack([x, y])


def test_gc_var2_asymmetry():
    signals = generate_var2_process(n_timepoints=5000)
    result = compute_gc(signals, order=2, fs=1000.0)

    gc = result["gc"]
    assert gc.shape[0] == 2
    assert gc.shape[1] == 2

    gc_x2y = np.trapezoid(gc[1, 0, :], result["freq"])
    gc_y2x = np.trapezoid(gc[0, 1, :], result["freq"])

    assert gc_x2y > gc_y2x * 2, (
        f"Expected X→Y ({gc_x2y:.4f}) > 2 * Y→X ({gc_y2x:.4f})"
    )


def test_gc_returns_correct_keys():
    signals = generate_var2_process(n_timepoints=3000)
    result = compute_gc(signals, order=2, fs=1000.0)
    assert "freq" in result
    assert "gc" in result
    assert "order_used" in result
    assert result["order_used"] == 2


def test_gc_insufficient_data():
    signals = np.random.randn(3, 10)
    with pytest.raises(ValueError, match="Insufficient data"):
        compute_gc(signals, order=5, fs=1000.0)


def test_gc_freq_axis_range():
    signals = generate_var2_process(n_timepoints=3000)
    fs = 500.0
    result = compute_gc(signals, order=2, fs=fs)
    assert result["freq"][0] == 0
    assert result["freq"][-1] == fs / 2


def test_order_select_recovers_var2():
    signals = generate_var2_process(n_timepoints=5000)
    selected = select_order(signals, max_order=10, criterion="bic")
    assert 1 <= selected <= 4, f"Expected order near 2, got {selected}"


def test_order_select_aic():
    signals = generate_var2_process(n_timepoints=5000)
    selected = select_order(signals, max_order=10, criterion="aic")
    assert 1 <= selected <= 5


def test_order_select_invalid_criterion():
    signals = generate_var2_process(n_timepoints=1000)
    with pytest.raises(ValueError, match="Unknown criterion"):
        select_order(signals, max_order=5, criterion="hqc")
