"""Lossless LC transmission line + reflection / standing-wave physics.

The line has characteristic impedance ``Z0`` and phase velocity ``V_P``.
Reflection coefficients at the load and source, the standing-wave ratio, the
dispersion relation (phase vs group velocity) and the step-response bounce
algebra are all derived here.
"""

from __future__ import annotations

import numpy as np

Z0 = 50.0          # characteristic impedance of the line [ohm]
V_P = 2.0e8        # phase velocity [m/s] (velocity factor ~0.67 of free space)


def gamma_load(Z_L, Z0=Z0):
    """Reflection coefficient at the line load (Z_L = open -> +1)."""
    if Z_L is None or np.isinf(Z_L):
        return 1.0
    return float((Z_L - Z0) / (Z_L + Z0))


def gamma_source(Z_s, Z0=Z0):
    """Reflection coefficient seen at the source (Z_s = open -> +1)."""
    if Z_s is None or np.isinf(Z_s):
        return 1.0
    return float((Z_s - Z0) / (Z_s + Z0))


def swr(Z_L, Z0=Z0):
    """Standing-wave ratio = |1 + Gamma| / |1 - Gamma|."""
    g = gamma_load(Z_L, Z0)
    mag = abs(g)
    a = 1.0 + mag
    b = 1.0 - mag
    if b == 0.0:
        return float("inf")
    return a / b


def dispersion(omega, beta2=0.0):
    """Dispersion relation k(omega) = (omega / V_P) * (1 + beta2*omega^2).

    Returns (phase velocity v_p = omega/k, group velocity v_g = d(omega)/d(k)).
    """
    k = (omega / V_P) * (1.0 + beta2 * omega ** 2)
    v_p = omega / k
    dk_domega = (1.0 / V_P) * (1.0 + 3.0 * beta2 * omega ** 2)
    v_g = 1.0 / dk_domega if dk_domega > 0.0 else np.inf
    return float(v_p), float(v_g)


def launched_wave(V_s, Z_s, Z0=Z0):
    """Initial forward-wave amplitude launched by a step source V_s through Z_s."""
    Z_s = np.inf if Z_s is None or np.isinf(Z_s) else float(Z_s)
    if np.isinf(Z_s):
        return float(V_s)
    return float(V_s * Z0 / (Z0 + Z_s))


def load_response(V_s, Z_s, Z_L, T, t, order=6):
    """Load voltage step response including reflected bounces (Heaviside sums).

    Bounces at the load arrive at t = (2m-1)*T for m = 1, 2, ... with amplitudes
    (Gamma_L * Gamma_s)^(m-1) * Gamma_L * V+0.
    """
    V_p0 = launched_wave(V_s, Z_s, Z0)
    G_L = gamma_load(Z_L, Z0)
    G_s = gamma_source(Z_s, Z0)

    def F(tau):
        return V_p0 if tau > 0 else 0.0

    V_L = F(t - T)
    acc = 0.0
    for m in range(1, order + 1):
        amp = (G_s * G_L) ** (m - 1) * G_L
        arrival = (2 * m - 1) * T
        if t >= arrival:
            acc += amp * F(t - arrival + T)
    V_L += acc
    # load current: I = (F(t-T) - B(t+T))/Z0, B(s) = G_L * F(s - T)
    B_val = G_L * F(t)
    I_L = (F(t - T) - B_val) / Z0
    return V_L, I_L


def standing_wave_pattern(V_s, Z_s, Z_L, f, L, t=0.0):
    """Complex spatial waveform of a CW tone on the line.

    V(x) = V+0 * (exp(-j k x) + G_L * exp(j k (L - x)))   [phasor, e^{j w t} convention]
    Returns (x array, V(x) complex array, forward, backward waves).
    """
    V_p0 = launched_wave(V_s, Z_s, Z0)
    w = 2.0 * np.pi * f
    k = w / V_P
    x = np.linspace(0.0, L, 200)
    Vf = V_p0 * np.exp(-1j * k * x)
    Vb = gamma_load(Z_L, Z0) * V_p0 * np.exp(1j * k * (L - x))
    V = Vf + Vb
    return x, V, Vf, Vb
