"""Experiments: transient line response, ring metrics, parameter sweeps."""

from __future__ import annotations

import numpy as np

from .line import (V_P, Z0, dispersion, gamma_load, gamma_source, launched_wave,
                   load_response, swr, standing_wave_pattern)
from .logic import RingLogicGate
from .ring import RingOscillator

# physical constants
C_PRIME = 1.0 / (Z0 * V_P)     # capacitance per unit length [F/m]
L_PRIME = Z0 / V_P             # inductance per unit length [H/m]


# ----------------------------------------------------------------- line
def line_stored_energy(V_L, I_L, L):
    """Stored energy in a traveling-wave line: E = 0.5*int(L' I^2 dx + C' V^2 dx)."""
    E_ind = 0.5 * L_PRIME * L * I_L ** 2
    E_cap = 0.5 * C_PRIME * L * V_L ** 2
    return E_ind + E_cap


def transient_line(Z_L=50.0, Z_s=1000.0, V_s=1.0, L=0.5, t_end=None, n_t=240):
    """Step-response of the line: load voltage / current / stored energy."""
    if t_end is None:
        t_end = 8.0 * L / V_P
    T = L / V_P
    ts = np.linspace(0.0, max(t_end, 1e-12), n_t)
    V_Ls, I_Ls, Es = [], [], []
    for t in ts:
        V_L, I_L = load_response(V_s, Z_s, Z_L, T, float(t))
        V_Ls.append(V_L)
        I_Ls.append(I_L)
        Es.append(line_stored_energy(V_L, I_L, L))
    return ts, np.array(V_Ls), np.array(I_Ls), np.array(Es)


# ----------------------------------------------------------------- ring
def ring_metrics(N, tau_inv, tau_line, gain, V_sw, C_stage):
    r = RingOscillator(N_stages=N, tau_inv=tau_inv, tau_line=tau_line,
                       gain=gain, V_sw=V_sw, C_stage=C_stage)
    return {
        "ring": r,
        "period": r.T,
        "frequency": r.f,
        "stored_energy": r.stored_energy(),
        "switching_power": r.switching_power(),
    }


# ----------------------------------------------------------------- sweeps
def sweep_cable_length(N=6, tau_inv=8e-9, gain=5.0, V_sw=1.0, C_stage=1e-15,
                      L_values=(0.1, 0.5, 1.0, 2.0, 5.0, 10.0)):
    rows = []
    for L in L_values:
        tau_line = L / V_P
        m = ring_metrics(N, tau_inv, tau_line, gain, V_sw, C_stage)
        rows.append({"L": L, "tau_line": tau_line, "period": m["period"],
                     "frequency": m["frequency"], "energy": m["stored_energy"],
                     "power": m["switching_power"]})
    return rows


def sweep_mismatch(Z_values=(20.0, 50.0, 100.0, 200.0, 500.0, 1000.0, np.inf)):
    rows = []
    for Z_L in Z_values:
        rows.append({"Z_L": Z_L, "swr": swr(Z_L), "gamma_L": gamma_load(Z_L),
                     "gamma_s": gamma_source(1000.0)})
    return rows


def sweep_gain(N=6, tau_inv=8e-9, tau_line=2e-9, V_sw=1.0, C_stage=1e-15,
              gain_values=(1.0, 2.0, 5.0, 8.0, 10.0)):
    rows = []
    for g in gain_values:
        m = ring_metrics(N, tau_inv, tau_line, g, V_sw, C_stage)
        rows.append({"gain": g, "period": m["period"], "frequency": m["frequency"],
                     "energy": m["stored_energy"], "power": m["switching_power"]})
    return rows


def sweep_energy_per_operation(N=6, tau_inv=8e-9, tau_line=2e-9, V_sw=1.0,
                               C_stage=1e-15, gain=5.0, adiabatic=False):
    """Resonator-based logic gate: energy per operation vs loop parameters."""
    gate = RingLogicGate(N_stages=N, tau_inv=tau_inv, tau_line=tau_line,
                          gain=gain, V_sw=V_sw, C_stage=C_stage, adiabatic=adiabatic)
    return [{
        "N": N, "gain": gain, "frequency": gate.f,
        "E_op": gate.energy_per_operation(),
        "E_supply_op": gate.supply_energy_per_operation(),
        "P": gate.P,
        "adiabatic": adiabatic,
    }]


def benchmark_normal_vs_combined(N=6, tau_inv=8e-9, tau_line=2e-9, gain=5.0,
                                 V_sw=1.0, C_stage=1e-15):
    """Benchmark: normal single-rail digital (1 bit/op) vs combined-state (2 bits/op).

    Normal design: one physical signal carries one bit per loop iteration.
    Combined design: same physical signal carries two bits per loop iteration
    via amplitude level + phase (2 bits per symbol, QAM-style).
    """
    ring = RingOscillator(N_stages=N, tau_inv=tau_inv, tau_line=tau_line,
                           gain=gain, V_sw=V_sw, C_stage=C_stage)
    E_op = ring.stored_energy()          # energy per loop iteration
    f = ring.f
    normal = {"bits_per_op": 1.0, "E_per_op": E_op, "f": f, "label": "normal (1 bit/op)"}
    combined = {"bits_per_op": 2.0, "E_per_op": E_op, "f": f, "label": "combined (2 bits/op)"}
    return {"normal": normal, "combined": combined, "E_op": E_op, "f": f}
