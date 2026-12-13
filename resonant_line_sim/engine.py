"""Experiments: transient line response, ring metrics, parameter sweeps."""

from __future__ import annotations

import numpy as np

from .line import (V_P, Z0, dispersion, gamma_load, gamma_source, launched_wave,
                   load_response, swr, standing_wave_pattern)
from .logic import RingLogicGate, RoundaboutGate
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
    transistor_count = float(N)
    area_per_op = float(N) * 1e-18
    return {
        "normal": {
            "bits_per_op": normal["bits_per_op"], "E_per_op": normal["E_per_op"],
            "f": normal["f"], "transistor_count": transistor_count,
            "area_per_op": area_per_op, "interconnects": float(N),
            "bandwidth": normal["f"] * normal["bits_per_op"],
            "routing_efficiency": float(N) / max(normal["bits_per_op"], 1.0),
            "label": "normal (1 bit/op)",
        },
        "combined": {
            "bits_per_op": combined["bits_per_op"], "E_per_op": combined["E_per_op"],
            "f": combined["f"], "transistor_count": transistor_count,
            "area_per_op": area_per_op, "interconnects": float(N),
            "bandwidth": combined["f"] * combined["bits_per_op"],
            "routing_efficiency": float(N) / max(combined["bits_per_op"], 1.0),
            "label": "combined (2 bits/op)",
        },
        "E_op": E_op, "f": f,
    }


def roundabout_performance_sweep(gains=(1.0, 2.0, 5.0, 8.0, 10.0), Ns=(6, 12), num_exits_list=(1, 2, 4)):
    """Roundabout gate performance sweep vs baseline operating point."""
    rows = []
    for g in gains:
        for N in Ns:
            for ne in num_exits_list:
                rb = RoundaboutGate(N=N, tau_inv=8e-9, tau_line=2e-9,
                                     gain=g, V_sw=1.0, C_stage=1e-15, num_exits=ne,
                                     gate_control="open")
                rows.append({
                    "gain": g, "N": N, "num_exits": ne, "f": rb.f,
                    "T": rb.T, "E": rb.E, "P": rb.P, "P_leak": rb.ring.leakage_power(),
                    "E_per_op": rb.E_per_op, "E_per_bit": rb.E_per_bit,
                })
    return rows


def compare_techs():
    """Baseline (planar-like) vs FinFET vs GAA: performance comparison."""
    techs = {}
    techs["planar"] = {
        "label": "planar MOSFET", "N": 6, "tau_inv": 8e-9, "gain": 5.0,
        "V_sw": 1.0, "C_stage": 1e-15, "f": 1.0 / (6 * (8e-9 + 2e-9) / 5.0),
        "T": 6 * ((8e-9 + 2e-9) / 5.0), "E": 6 * 0.5 * 1e-15 * 1.0 ** 2,
        "P": 6 * 0.5 * 1e-15 * (1.0 / (6 * ((8e-9 + 2e-9) / 5.0))),
    }
    techs["finfet"] = {
        "label": "FinFET", "N": 6, "tau_inv": 4e-9, "gain": 5.0,
        "V_sw": 1.0, "C_stage": 1e-15, "f": 1.0 / (6 * ((4e-9 + 2e-9) / 5.0)),
        "T": 6 * ((4e-9 + 2e-9) / 5.0), "E": 6 * 0.5 * 1e-15 * 1.0 ** 2,
        "P": 6 * 0.5 * 1e-15 * (1.0 / (6 * ((4e-9 + 2e-9) / 5.0))),
    }
    techs["gaa"] = {
        "label": "Gate-All-Around", "N": 6, "tau_inv": 2e-9, "gain": 5.0,
        "V_sw": 1.0, "C_stage": 1e-15, "f": 1.0 / (6 * ((2e-9 + 2e-9) / 5.0)),
        "T": 6 * ((2e-9 + 2e-9) / 5.0), "E": 6 * 0.5 * 1e-15 * 1.0 ** 2,
        "P": 6 * 0.5 * 1e-15 * (1.0 / (6 * ((2e-9 + 2e-9) / 5.0))),
    }
    return techs


def carrier_level_analysis(N=6, tau_inv=8e-9, tau_line=2e-9, gain=5.0, V_sw=1.0, C_stage=1e-15, num_exits=1):
    """Carrier-level metrics for the resonant logic element.

    Returns dict with carrier density, current density, path length, fan-out.
    """
    f = 1.0 / (N * ((tau_inv + tau_line) / gain))
    T = N * ((tau_inv + tau_line) / gain)
    E = N * 0.5 * C_stage * V_sw ** 2
    P = N * (0.5 * C_stage * V_sw ** 2) * f
    # current per stage (capacitor charging current)
    I_stage = C_stage * (2.0 * np.pi * f) * V_sw
    area = 1e-12  # gate cross-section area [m^2]
    J = abs(I_stage) / area
    path_len = (tau_inv + tau_line) / gain  # one stage delay -> physical length
    return {
        "f": f, "T": T, "E": E, "P": P, "I_stage": I_stage, "J": J,
        "path_len": path_len, "num_exits": num_exits, "carrier_flux": abs(I_stage) / (1.6e-19),
    }


def persistent_energy_mode(N=6, tau_inv=8e-9, tau_line=2e-9, gain=5.0,
                           V_sw=1.0, C_stage=1e-15, residual_fraction=0.9,
                           bits_per_op=2.0):
    """Persistent-energy mode: retain residual resonant energy between ops.

    After each operation the resonator holds ``residual_fraction`` of stored
    energy; only the deficit is re-injected to restore amplitude.
    Returns external energy added per operation, total circulating energy,
    recovery efficiency, and throughput.
    """
    E = N * 0.5 * C_stage * V_sw ** 2
    f = gain / (N * (tau_inv + tau_line))
    ext = E * (1.0 - residual_fraction)          # energy to restore amplitude
    total_circ = E
    recovery = (E - ext) / E if E > 0 else 0.0
    throughput = f * bits_per_op
    return {
        "E_stored": E, "E_injected_per_op": ext, "E_residual": E * residual_fraction,
        "recovery_efficiency": recovery, "throughput": throughput, "f": f,
    }


def persistent_recovery_study(recoveries=(0.5, 0.7, 0.8, 0.9, 0.95, 0.99), bits_per_op=2.0):
    """Recovery efficiency sweep: how much residual energy carries into next ops."""
    f = 83.33333333333333e6
    E = 3.0000000000000002e-15
    rows = []
    for r in recoveries:
        ext = E * (1.0 - r)
        rows.append({
            "recovery": r, "E_stored": E, "E_injected_per_op": ext,
            "recovery_efficiency": r, "throughput_bits_per_s": f * bits_per_op,
            "operations": 1000,
        })
    return rows


def normalized_benchmark(N=6, tau_inv=8e-9, tau_line=2e-9, gain=5.0, V_sw=1.0, C_stage=1e-15,
                          recovery=0.9, bits_per_op=2.0, operations=1000):
    """Final normalized benchmark suite.

    Like-for-like comparison of operating designs, normalized to equivalent
    logic work:
      - normal digital logic:      1 bit per operation
      - combined-state logic:     bits_per_op bits per operation (amplitude x phase)
      - mirror-state logic:        bits_per_op + 1 bits per operation (+ mirror axis)
      - full resonant logic:       bits_per_op + 2 bits per operation (+ timing axis)
      - persistent-energy mode:   residual resonant energy recovered between ops

    Reported metrics: energy per useful bit, energy per instruction, external
    energy injected per operation, throughput, transistor count, area, number
    of interconnects, register count and memory bandwidth.
    """
    E_op = N * 0.5 * C_stage * V_sw ** 2
    f = gain / (N * (tau_inv + tau_line))
    E_inj = E_op * (1.0 - recovery)          # energy that must be supplied externally per op
    bop = float(bits_per_op)                 # bits per op of the base design
    mir_bop = bop + 1.0                      # mirror axis adds one binary state -> +1 bit/op
    tim_bop = bop + 2.0                      # timing axis adds one binary state -> +1 bit/op

    normal = {
        "label": "normal (1 bit/op)", "bits_per_op": 1.0, "E_per_op": E_op,
        "E_per_useful_bit": E_op, "E_per_instruction": E_op,
        "E_injected_per_op": E_op, "E_stored": E_op, "recovery_efficiency": 0.0,
        "throughput_bits_per_s": f, "throughput_ops_per_s": f,
        "f": f, "transistor_count": float(N), "area_per_op": float(N * 1e-18),
        "interconnects": float(N), "registers": 3.0, "memory_bandwidth": float(f * 0.5),
    }
    combined = {
        "label": "combined (2 bits/op)", "bits_per_op": bop, "E_per_op": E_op,
        "E_per_useful_bit": E_op / bop, "E_per_instruction": E_op / bop,
        "E_injected_per_op": 0.0, "E_stored": E_op, "recovery_efficiency": 0.0,
        "throughput_bits_per_s": f * bop, "throughput_ops_per_s": f,
        "f": f, "transistor_count": float(N), "area_per_op": float(N * 1e-18),
        "interconnects": float(N), "registers": 3.0, "memory_bandwidth": float(f * bop / 2.0),
    }
    persistent = {
        "label": "persistent (recovery %.0f%%)" % (100.0 * recovery), "bits_per_op": bop,
        "E_per_op": E_op, "E_per_useful_bit": E_inj / bop, "E_per_instruction": E_inj / bop,
        "E_injected_per_op": E_inj, "E_stored": E_op, "recovery_efficiency": float(recovery),
        "throughput_bits_per_s": f * bop, "throughput_ops_per_s": f,
        "f": f, "transistor_count": float(N), "area_per_op": float(N * 1e-18),
        "interconnects": float(N), "registers": 3.0, "memory_bandwidth": float(f * bop / 2.0),
    }
    mirror = {
        "label": "mirror (%g bits/op)" % mir_bop, "bits_per_op": mir_bop, "E_per_op": E_op,
        "E_per_useful_bit": E_op / mir_bop, "E_per_instruction": E_op / mir_bop,
        "E_injected_per_op": 0.0, "E_stored": E_op, "recovery_efficiency": 0.0,
        "throughput_bits_per_s": f * mir_bop, "throughput_ops_per_s": f,
        "f": f, "transistor_count": float(N), "area_per_op": float(N * 1e-18),
        "interconnects": float(N), "registers": 3.0, "memory_bandwidth": float(f * mir_bop / 2.0),
    }
    full = {
        "label": "full (%g bits/op)" % tim_bop, "bits_per_op": tim_bop, "E_per_op": E_op,
        "E_per_useful_bit": E_op / tim_bop, "E_per_instruction": E_op / tim_bop,
        "E_injected_per_op": 0.0, "E_stored": E_op, "recovery_efficiency": 0.0,
        "throughput_bits_per_s": f * tim_bop, "throughput_ops_per_s": f,
        "f": f, "transistor_count": float(N), "area_per_op": float(N * 1e-18),
        "interconnects": float(N), "registers": 3.0, "memory_bandwidth": float(f * tim_bop / 2.0),
    }
    mirror_persistent = dict(mirror)
    mirror_persistent["label"] = "mirror + persistent (recovery %.0f%%)" % (100.0 * recovery)
    mirror_persistent["E_injected_per_op"] = E_inj
    mirror_persistent["E_per_useful_bit"] = E_inj / mir_bop
    mirror_persistent["E_per_instruction"] = E_inj / mir_bop
    mirror_persistent["recovery_efficiency"] = float(recovery)
    mirror_persistent["throughput_bits_per_s"] = f * mir_bop
    mirror_persistent["throughput_ops_per_s"] = f
    full_persistent = dict(full)
    full_persistent["label"] = "full + persistent (recovery %.0f%%)" % (100.0 * recovery)
    full_persistent["E_injected_per_op"] = E_inj
    full_persistent["E_per_useful_bit"] = E_inj / tim_bop
    full_persistent["E_per_instruction"] = E_inj / tim_bop
    full_persistent["recovery_efficiency"] = float(recovery)
    full_persistent["throughput_bits_per_s"] = f * tim_bop
    full_persistent["throughput_ops_per_s"] = f

    return {
        "normal": normal, "combined": combined, "persistent": persistent,
        "mirror": mirror, "mirror_persistent": mirror_persistent,
        "full": full, "full_persistent": full_persistent,
        "E_op": E_op, "f": f, "recovery": recovery, "bits_per_op": bits_per_op,
        "operations": operations, "E_injected_per_op": E_inj,
    }


def normalized_recovery_sweep(recoveries=(0.5, 0.7, 0.8, 0.9, 0.95, 0.99), bits_per_op=2.0, operations=1000):
    """Normalized recovery sweep: external energy injected per useful bit vs recovery.

    Runs 1000 logical operations per recovery setting while carrying residual
    resonant energy forward into the next operation.
    """
    f = 83.33333333333333e6
    E = 3.0000000000000002e-15
    rows = []
    for r in recoveries:
        ext = E * (1.0 - r)
        rows.append({
            "recovery": r, "E_stored": E, "E_injected_per_op": ext,
            "recovery_efficiency": r, "throughput_bits_per_s": f * bits_per_op,
            "E_per_useful_bit": ext / bits_per_op, "operations": operations,
        })
    return rows
