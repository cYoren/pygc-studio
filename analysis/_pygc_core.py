"""Vendored core from ViniciusLima94/pyGC (not pip-installable)."""
from __future__ import annotations
import numpy as np
from scipy import linalg


def xcorr(x: np.ndarray, y: np.ndarray, maxlags: int) -> tuple[np.ndarray, np.ndarray]:
    n_vars = x.shape[0]
    n_obs = x.shape[1]
    lags = np.arange(0, maxlags)
    rxx = np.zeros((len(lags), n_vars, n_vars))
    for k in lags:
        rxx[k, :, :] = x[:, :n_obs - k] @ y[:, k:].T / n_obs
    return lags, rxx


def yule_walker(X: np.ndarray, order: int, maxlags: int = 100) -> tuple[np.ndarray, np.ndarray]:
    n_vars, n_obs = X.shape[0], X.shape[1]
    X_2d = X[:, :, np.newaxis] if X.ndim == 2 else X

    n_vars = X_2d.shape[0]
    n_trials = X_2d.shape[2]

    ar = np.zeros((order, n_vars, n_vars))
    sig = np.zeros((n_vars, n_vars))

    for trial in range(n_trials):
        x_trial = X_2d[:, :, trial]
        mean = x_trial.mean(axis=1, keepdims=True)
        x_trial = x_trial - mean

        _, rxx = xcorr(x_trial, x_trial, maxlags)

        R = np.zeros((order * n_vars, order * n_vars))
        r = np.zeros((order * n_vars, n_vars))

        for i in range(order):
            for j in range(order):
                R[i * n_vars:(i + 1) * n_vars, j * n_vars:(j + 1) * n_vars] = rxx[abs(i - j)]
            r[i * n_vars:(i + 1) * n_vars, :] = rxx[i + 1]

        coeffs = linalg.solve(R, r)

        for lag in range(order):
            ar[lag] += coeffs[lag * n_vars:(lag + 1) * n_vars].T / n_trials

        residual_cov = rxx[0].copy()
        for lag in range(order):
            residual_cov -= ar[lag] @ rxx[lag + 1].T
        sig += residual_cov / n_trials

    return ar, sig


def compute_transfer_function(
    ar: np.ndarray,
    sig: np.ndarray,
    freq: np.ndarray,
    fs: float,
) -> tuple[np.ndarray, np.ndarray]:
    order = ar.shape[0]
    n_vars = ar.shape[1]
    n_freq = len(freq)

    H = np.zeros((n_vars, n_vars, n_freq), dtype=complex)
    S = np.zeros((n_vars, n_vars, n_freq), dtype=complex)

    for fi, f in enumerate(freq):
        A = np.eye(n_vars, dtype=complex)
        for lag in range(order):
            A -= ar[lag] * np.exp(-2j * np.pi * f * (lag + 1) / fs)
        A_inv = linalg.inv(A)
        H[:, :, fi] = A_inv
        S[:, :, fi] = A_inv @ sig @ A_inv.conj().T

    return H, S


def granger_causality(
    S: np.ndarray,
    H: np.ndarray,
    Z: np.ndarray,
) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    n_freq = H.shape[2]

    Hxx = H[0, 0, :]
    Hxy = H[0, 1, :]
    Hyx = H[1, 0, :]
    Hyy = H[1, 1, :]

    Hxx_tilda = Hxx + (Z[0, 1] / Z[0, 0]) * Hxy
    Hyy_circ = Hyy + (Z[1, 0] / Z[1, 1]) * Hyx

    Syy = (Hyy_circ * Z[1, 1] * np.conj(Hyy_circ)
           + Hyx * (Z[0, 0] - Z[1, 0] ** 2 / Z[1, 1]) * np.conj(Hyx))
    Sxx = (Hxx_tilda * Z[0, 0] * np.conj(Hxx_tilda)
           + Hxy * (Z[1, 1] - Z[0, 1] ** 2 / Z[0, 0]) * np.conj(Hxy))

    gc_x2y = np.log(Syy / (Hyy_circ * Z[1, 1] * np.conj(Hyy_circ))).real
    gc_y2x = np.log(Sxx / (Hxx_tilda * Z[0, 0] * np.conj(Hxx_tilda))).real

    gc_inst = np.zeros(n_freq)
    for i in range(n_freq):
        gc_inst[i] = np.log(
            (Hxx_tilda[i] * Z[0, 0] * np.conj(Hxx_tilda[i]))
            * (Hyy_circ[i] * Z[1, 1] * np.conj(Hyy_circ[i]))
            / np.linalg.det(S[:, :, i])
        ).real

    return gc_x2y, gc_y2x, gc_inst
