from __future__ import annotations
import numpy as np
from scipy import linalg


def _fit_ar_residuals(signals: np.ndarray, order: int) -> np.ndarray:
    n_channels, n_timepoints = signals.shape
    n_obs = n_timepoints - order

    Y = signals[:, order:]
    X = np.zeros((n_channels * order, n_obs))
    for lag in range(1, order + 1):
        X[(lag - 1) * n_channels : lag * n_channels, :] = signals[:, order - lag : n_timepoints - lag]

    coeffs = Y @ X.T @ linalg.pinv(X @ X.T)
    residuals = Y - coeffs @ X
    return residuals


def _log_det(matrix: np.ndarray) -> float:
    sign, logdet = np.linalg.slogdet(matrix)
    if sign <= 0:
        return np.inf
    return logdet


def select_order(
    signals: np.ndarray,
    max_order: int = 20,
    criterion: str = "bic",
) -> int:
    n_channels, n_timepoints = signals.shape
    n_params_per_order = n_channels * n_channels

    best_order = 1
    best_score = np.inf

    for order in range(1, max_order + 1):
        n_obs = n_timepoints - order
        if n_obs < 2 * n_params_per_order * order:
            break

        residuals = _fit_ar_residuals(signals, order)
        cov = residuals @ residuals.T / n_obs
        log_det = _log_det(cov)

        k = n_params_per_order * order
        if criterion == "bic":
            score = log_det + k * np.log(n_obs) / n_obs
        elif criterion == "aic":
            score = log_det + 2 * k / n_obs
        else:
            raise ValueError(f"Unknown criterion: {criterion}. Use 'aic' or 'bic'.")

        if score < best_score:
            best_score = score
            best_order = order

    return best_order
