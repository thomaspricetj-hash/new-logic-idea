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


MIRROR_STATES = 2   # mirror axis: symmetric / antisymmetric
TIMING_STATES = 2   # timing axis: early / late


def capacity_bits(*state_counts):
    """Information capacity per symbol: log2(prod of state counts) [bits].

    Design ladder (each added state axis is binary -> exactly +1 bit/symbol):
      normal   : (amp)               -> capacity_bits(2)          = 1 bit/symbol
      combined : (amp, phase)       -> capacity_bits(2, 2)       = 2 bits/symbol
      mirror   : (amp, phase, mirror)-> capacity_bits(2, 2, 2)     = 3 bits/symbol
      full     : (amp, phase, mirror, timing)
                                        -> capacity_bits(2, 2, 2, 2) = 4 bits/symbol
    """
    n = 1.0
    for s in state_counts:
        n *= float(s)
    return float(np.log2(n)) if n > 1 else 0.0


def pack_state(amp, phase=0, mirror=0, timing=0):
    """Pack (amp, phase, mirror, timing) into a single resonant symbol.

    Bit layout (MSB -> LSB): amp, phase, mirror, timing.
    """
    return ((int(amp) & 1) << 3) | ((int(phase) & 1) << 2) | ((int(mirror) & 1) << 1) | (int(timing) & 1)


def unpack_state(code):
    """Unpack a resonant symbol code into (amp, phase, mirror, timing)."""
    c = int(code)
    return ((c >> 3) & 1, (c >> 2) & 1, (c >> 1) & 1, c & 1)


def logic_gate(op, a, b):
    """Logic gate on packed resonant states (bit fields: amp, phase, mirror, timing).

    AND / OR / XOR are field-wise bitwise logic on the packed symbol.
    MIRROR flips the mirror axis (symmetric <-> antisymmetric).
    TIMING flips the timing axis (early <-> late).
    """
    a, b = int(a), int(b)
    if op == "AND":
        return int(a & b)
    if op == "OR":
        return int(a | b)
    if op == "XOR":
        return int(a ^ b)
    if op == "MIRROR":
        return int(a ^ (1 << 1))
    if op == "TIMING":
        return int(a ^ (1 << 0))
    raise ValueError(f"unsupported op: {op}")


def combined_logic_network(ops, codes=(0, 1, 2, 3)):
    """Chain combined-state logic gates; returns the final output value."""
    a, b = codes[0], codes[1]
    out = b
    for op, x, y in ops:
        out = logic_gate(op, x, y)
    return out


class RoundaboutGate:
    """Roundabout-style gate: circular carrier region (loop) with source,
    drains (exits) and control gates for entry/circulation/exit.

    The circular carrier is the resonant ring loop; the transistor is the
    inverter stage providing gain. Drains are taps on the loop.
    """

    def __init__(self, N=6, tau_inv=8e-9, tau_line=2e-9, gain=5.0, V_sw=1.0,
                 C_stage=1e-15, num_exits=1, gate_control="open", persistent=False, recovery=0.9):
        self.ring = RingOscillator(N_stages=N, tau_inv=tau_inv, tau_line=tau_line,
                                    gain=gain, V_sw=V_sw, C_stage=C_stage)
        self.N = N
        self.tau_inv = tau_inv
        self.tau_line = tau_line
        self.gain = gain
        self.V_sw = V_sw
        self.C_stage = C_stage
        self.num_exits = num_exits
        self.gate_control = gate_control
        self.f = self.ring.f
        self.T = self.ring.T
        self.E = self.ring.stored_energy()
        self.P = self.ring.switching_power()
        self.E_per_op = self.E
        self.E_per_bit = self.E_per_op / max(self.num_exits, 1)
        self.persistent = bool(persistent)
        self.recovery = float(recovery)
        self.E_injected_per_op = self.E * (1.0 - self.recovery) if self.persistent else self.E
        self.recovery_efficiency = float(self.recovery) if self.persistent else 0.0
        self.E_per_useful_bit = self.E_injected_per_op / max(self.num_exits, 1)
        self.throughput_bits_per_s = self.f * max(self.num_exits, 1)


class MultiExitRoundabout:
    """Multi-exit roundabout: one source, several drains, each gate-controlled."""

    def __init__(self, N=6, tau_inv=8e-9, tau_line=2e-9, gain=5.0, V_sw=1.0,
                 C_stage=1e-15, exits=(1, 2, 3, 4), controls=(1, 1, 1, 1), persistent=False, recovery=0.9):
        self.N = N
        self.tau_inv = tau_inv
        self.tau_line = tau_line
        self.gain = gain
        self.V_sw = V_sw
        self.C_stage = C_stage
        self.exits = list(exits)
        self.controls = list(controls)
        self.f = 1.0 / (N * ((tau_inv + tau_line) / gain))
        self.T = N * ((tau_inv + tau_line) / gain)
        self.E = N * 0.5 * C_stage * V_sw ** 2
        self.P = N * (0.5 * C_stage * V_sw ** 2) * self.f
        self.num_exits = len(self.exits)
        self.persistent = bool(persistent)
        self.recovery = float(recovery)
        self.E_injected_per_op = self.E * (1.0 - self.recovery) if self.persistent else self.E
        self.recovery_efficiency = float(self.recovery) if self.persistent else 0.0
        self.E_per_useful_bit = self.E_injected_per_op / max(self.num_exits, 1)
        self.throughput_bits_per_s = self.f * max(self.num_exits, 1)

    def drain_outputs(self):
        """Gated outputs at each exit: out_k = V_sw * control_k."""
        return [float(self.V_sw * c) for c in self.controls]

    def frequency(self):
        return self.f

    def energy(self):
        return self.E


class RoutingFabric:
    """Two roundabout gates as a routing fabric: stage-1 fan-out, stage-2 route."""

    def __init__(self, gates):
        self.gates = list(gate for gate in gates)

    def frequency(self):
        return self.gates[-1].f

    def energy(self):
        return self.gates[-1].E

    def delay(self):
        return self.gates[-1].T

    def power(self):
        return self.gates[-1].P
