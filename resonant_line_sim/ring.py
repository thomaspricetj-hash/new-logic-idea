"""Transistor-feedback ring oscillator with transmission-line inter-stage delay."""

from __future__ import annotations

import numpy as np


class RingOscillator:
    """N-stage inverter ring whose feedback loop includes an LC line delay.

    The effective per-stage loop delay is ``tau_stage = (tau_inv + tau_line)/gain``
    where ``gain`` is the transistor feedback / transconductance strength
    (higher gain -> shorter effective inverter delay -> higher oscillation
    frequency).  The oscillation period is the round-trip loop delay
    ``T = N * tau_stage``.
    """

    def __init__(self, N_stages=6, tau_inv=8e-9, tau_line=0.0, gain=5.0,
                 V_sw=1.0, C_stage=1e-15):
        self.N = int(N_stages)
        self.tau_inv = float(tau_inv)
        self.tau_line = float(tau_line)
        self.gain = float(gain)
        self.V_sw = float(V_sw)
        self.C_stage = float(C_stage)
        self.leak_R = 1e5
        self.tau_stage = (self.tau_inv + self.tau_line) / self.gain
        self.T = self.N * self.tau_stage
        self.f = 1.0 / self.T

    # ------------------------------------------------------------------ energy
    def stored_energy(self):
        """Resonant energy sloshing in the loop (all stage capacitors)."""
        return self.N * 0.5 * self.C_stage * self.V_sw ** 2

    def leakage_power(self):
        """Leakage power (resistor per stage)."""
        return self.N * (self.V_sw ** 2) / max(self.leak_R, 1e-12)

    def switching_power(self):
        """Transistor switching power: energy per charge cycle * event rate."""
        E_cycle = 0.5 * self.C_stage * self.V_sw ** 2
        return self.N * E_cycle * self.f

    # ----------------------------------------------------------------- signal
    def node_voltage(self, stage_idx, t):
        """Approximate node voltage of stage ``stage_idx`` (lossless resonator)."""
        return self.V_sw * np.cos(2.0 * np.pi * self.f * t)
