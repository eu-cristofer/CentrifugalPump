"""
Curve-fitting and root-finding helpers.

Curve-fitting and root-finding helpers shared by the library and the workbench
(ADR-0009: promoted from ``pumpflow/mathx.py``).

- :class:`NaturalCubicSpline` -- natural cubic spline interpolation (the
  secondary curve fit; the degree-3 polynomial is the API 610 primary fit).
- :func:`r_squared` -- coefficient of determination.
- :func:`bisect_root` -- bracketed bisection root finder (SciPy is not a
  dependency of this project).
"""

from __future__ import annotations

from typing import Callable

import numpy as np

__all__ = ["NaturalCubicSpline", "r_squared", "bisect_root"]


# ---------------------------------------------------------------------------
# Natural cubic spline
# ---------------------------------------------------------------------------


class NaturalCubicSpline:
    """
    Natural cubic spline interpolation (second derivative = 0 at both ends).

    Parameters
    ----------
    x, y : array-like
        Sample points.  ``x`` need not be pre-sorted; duplicate ``x`` values are
        collapsed (mean ``y``) so the tridiagonal system stays well-posed for the
        small, occasionally-repeated FAT datasets.

    Examples
    --------
    >>> s = NaturalCubicSpline([0, 1, 2, 3], [0, 1, 4, 9])
    >>> round(float(s(1.5)), 3)
    2.2
    """

    def __init__(self, x, y) -> None:
        x = np.asarray(x, dtype=float)
        y = np.asarray(y, dtype=float)

        order = np.argsort(x)
        x, y = x[order], y[order]

        # Collapse duplicate abscissae (mean of the ordinates).
        ux, idx = np.unique(x, return_inverse=True)
        if len(ux) != len(x):
            uy = np.zeros_like(ux)
            counts = np.zeros_like(ux)
            np.add.at(uy, idx, y)
            np.add.at(counts, idx, 1.0)
            y = uy / counts
            x = ux

        if len(x) < 2:
            raise ValueError("NaturalCubicSpline needs at least 2 distinct points.")

        self.x = x
        self.y = y
        self.m = self._second_derivatives(x, y)

    @staticmethod
    def _second_derivatives(x: np.ndarray, y: np.ndarray) -> np.ndarray:
        n = len(x)
        h = np.diff(x)

        if n == 2:  # straight line — curvature is zero
            return np.zeros(2)

        # Tridiagonal system  A · m = d   with natural BCs m[0] = m[-1] = 0.
        a = np.zeros(n)  # sub-diagonal
        b = np.zeros(n)  # main diagonal
        c = np.zeros(n)  # super-diagonal
        d = np.zeros(n)  # rhs

        b[0] = b[-1] = 1.0  # natural boundary conditions

        for i in range(1, n - 1):
            a[i] = h[i - 1]
            b[i] = 2.0 * (h[i - 1] + h[i])
            c[i] = h[i]
            d[i] = 6.0 * ((y[i + 1] - y[i]) / h[i] - (y[i] - y[i - 1]) / h[i - 1])

        # Thomas algorithm.
        for i in range(1, n):
            w = a[i] / b[i - 1]
            b[i] -= w * c[i - 1]
            d[i] -= w * d[i - 1]

        m = np.zeros(n)
        m[-1] = d[-1] / b[-1]
        for i in range(n - 2, -1, -1):
            m[i] = (d[i] - c[i] * m[i + 1]) / b[i]
        return m

    def __call__(self, xq):
        xq = np.asarray(xq, dtype=float)
        scalar = xq.ndim == 0
        xq = np.atleast_1d(xq)

        # Locate the interval for each query point (clamped to the data range).
        idx = np.clip(np.searchsorted(self.x, xq) - 1, 0, len(self.x) - 2)

        x_i = self.x[idx]
        x_i1 = self.x[idx + 1]
        y_i = self.y[idx]
        y_i1 = self.y[idx + 1]
        m_i = self.m[idx]
        m_i1 = self.m[idx + 1]
        h = x_i1 - x_i

        a = (x_i1 - xq) / h
        b = (xq - x_i) / h
        out = a * y_i + b * y_i1 + ((a**3 - a) * m_i + (b**3 - b) * m_i1) * (h**2) / 6.0
        return float(out[0]) if scalar else out

    def sample(self, n: int = 100):
        """Return ``(xs, ys)`` of ``n`` evenly spaced samples across the data."""
        xs = np.linspace(self.x[0], self.x[-1], n)
        return xs, self(xs)


def r_squared(y_actual, y_pred) -> float:
    """Coefficient of determination, R²."""
    y_actual = np.asarray(y_actual, dtype=float)
    y_pred = np.asarray(y_pred, dtype=float)
    ss_res = float(np.sum((y_actual - y_pred) ** 2))
    ss_tot = float(np.sum((y_actual - np.mean(y_actual)) ** 2))
    if ss_tot == 0:
        return 1.0
    return 1.0 - ss_res / ss_tot


# ---------------------------------------------------------------------------
# Bracketed bisection
# ---------------------------------------------------------------------------


def bisect_root(
    f: Callable[[float], float],
    lo: float,
    hi: float,
    tol: float = 1e-10,
    max_iter: int = 200,
) -> float:
    """Root of ``f`` in ``[lo, hi]`` by bisection.

    The interval must bracket a sign change: ``f(lo) * f(hi) <= 0``.  Iteration
    stops when the bracket is narrower than ``tol`` or ``f`` is exactly zero.

    Raises
    ------
    ValueError
        If ``f(lo)`` and ``f(hi)`` have the same (strict) sign.

    Examples
    --------
    >>> round(bisect_root(lambda x: x * x - 2.0, 0.0, 2.0), 8)
    1.41421356
    >>> bisect_root(lambda x: x - 1.0, 1.0, 3.0)
    1.0
    """
    flo = float(f(lo))
    fhi = float(f(hi))
    if flo * fhi > 0.0:
        raise ValueError(
            f"bisect_root needs a sign change: f({lo}) = {flo:g} and "
            f"f({hi}) = {fhi:g} have the same sign."
        )
    if flo == 0.0:
        return float(lo)
    if fhi == 0.0:
        return float(hi)
    a, b = float(lo), float(hi)
    for _ in range(int(max_iter)):
        mid = 0.5 * (a + b)
        fm = float(f(mid))
        if fm == 0.0 or (b - a) < tol:
            return mid
        if flo * fm < 0.0:
            b = mid
        else:
            a, flo = mid, fm
    return 0.5 * (a + b)
