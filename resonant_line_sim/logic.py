"""Resonator-based logic gate: energy per operation, oscillation gain margin."""

from __future__ import annotations

import numpy as np

from .ring import RingOscillator


def oscillation_gain_margin(gains, N=None):
    """Loop gain around the ring: product of per-stage voltage gains.

    A regenerative ring needs loop gain > 1 for sustained oscillation with
    finite-amplitude stages; the oscillation frequency is then set by delays.
    """
    g = np.asarray(gains, dtype=float)
    prod = float(np.prod(g)) if g.size else 1.0
    return prod


class RingLogicGate:
    """A resonator-based logic element implemented as a transistor ring."""

    def __init__(self, N_stages=6, tau_inv=8e-9, tau_line=0.0, gain=5.0,
                 V_sw=1.0, C_stage=1e-15, adiabatic=False):
        self.ring = RingOscillator(N_stages=N_stages, tau_inv=tau_inv,
                                  tau_line=tau_line, gain=gain, V_sw=V_sw,
                                  C_stage=C_stage)
        self.N = N_stages
        self.C = C_stage
        self.V = V_sw
        self.f = self.ring.f
        self.T = self.ring.T
        self.E = self.ring.stored_energy()
        self.P = self.ring.switching_power()
        self.G = gain
        self.adiabatic = bool(adiabatic)
        self.efficiency = 0.92

    def energy_per_operation(self):
        """Energy associated with one logic operation (one loop traversal)."""
        if self.adiabatic:
            # adiabatic (gradual) switching: energy is ramped in slowly and
            # largely remains in the resonator -> minimal supply energy/op
            return self.E
        return self.E / max(self.efficiency, 1e-6)

    def supply_energy_per_operation(self, efficiency=0.92):
        """Transistor supply energy per operation (losses included)."""
        return self.E / max(efficiency, 1e-6)

    def oscillation_frequency(self):
        return self.f

    def gain_margin(self):
        return oscillation_gain_margin([self.G] * self.N, self.N)


class PressureLogicRing:
    """Acoustic/pressure-domain logic ring: high pressure = 1, low = 0."""

    def __init__(self, N=6, c=1500.0, L=1e-3, gain=5.0, P_high=1e5, P_low=0.0):
        self.N = N
        self.c = c
        self.L = L
        self.tau = L / c
        self.T = N * self.tau
        self.f = 1.0 / self.T
        self.gain = gain
        self.P_high = P_high
        self.P_low = P_low
        self.E = 0.5 * (L / (1500.0)) * (P_high - P_low) ** 2 * N if False else 0.0
        # acoustic stored energy: E = 0.5 * C_ac * dP^2, C_ac = L / Z_a
        Z_a = 1500.0 * 1.0  # acoustic impedance (a/A); simplified
        self.Z_a = Z_a
        self.E = 0.5 * (self.L / self.Z_a) * (P_high - P_low) ** 2

    def frequency(self):
        return self.f

    def energy(self):
        return self.E


def logic_gate(op, a, b):
    """Logic gate on 2-bit combined states (value encoded as amp/phase bits)."""
    if op == "AND":
        return int(a & b)
    if op == "OR":
        return int(a | b)
    if op == "XOR":
        return int(a ^ b)
    raise ValueError(f"unsupported op: {op}")


def combined_logic_network(ops, codes=(0, 1, 2, 3)):
    """Chain combined-state logic gates; returns the final output value."""
    a, b = codes[0], codes[1]
    out = b
    for op, x, y in ops:
        out = logic_gate(op, x, y)
    return out
