"""Plotting: amplitude vs time, phase vs position, standing waves, energy, velocities."""

from __future__ import annotations

import numpy as np
import matplotlib.pyplot as plt

from .line import V_P, Z0, dispersion, gamma_load, swr, standing_wave_pattern

plt.rcParams.update({"font.size": 11})


def plot_amplitude_vs_time(path, ts, V_L, I_L, E, ring):
    """Signal amplitude vs time, oscillation, stored energy."""
    fig, ax = plt.subplots(figsize=(9, 9))
    ax0 = ax
    ax0.plot(ts * 1e6, V_L, lw=1.5, label="V_load(t)")
    ax0.plot(ts * 1e6, I_L, lw=1.5, label="I_load(t)")
    ax0.set_xlabel("time [us]"); ax0.set_ylabel("V / I"); ax0.set_title("Transistor -> line -> load: response")
    ax0.legend(); ax0.grid(alpha=0.3)
    ax1 = fig.add_subplot(2, 2, 2)
    t_norm = np.linspace(0.0, 1.0, 1000) * ring.T
    ax1.plot(t_norm * 1e9, ring.V_sw * np.cos(2 * np.pi * ring.f * t_norm), lw=1.5, label="V_stage(t)")
    ax1.plot(t_norm * 1e9, ring.V_sw * np.cos(2 * np.pi * ring.f * (t_norm + ring.T / 4.0)), lw=0.8, ls="--", label="V_stage(t+tau/4)")
    ax1.set_xlabel("time [ns]"); ax1.set_ylabel("V [V]"); ax1.set_title("Ring oscillator node amplitude")
    ax1.legend(); ax1.grid(alpha=0.3)
    ax2 = fig.add_subplot(2, 2, 3)
    ax2.plot(ts, E, lw=1.5, label="line E")
    ax2.set_xlabel("time [s]"); ax2.set_ylabel("E [J]"); ax2.set_title("Stored energy vs time")
    ax2.legend(); ax2.grid(alpha=0.3)
    fig.tight_layout()
    fig.savefig(path, dpi=140)
    plt.close(fig)


def plot_phase_vs_position(path, f=1e9, L=0.5, N=64):
    """Phase vs position along the line for a CW tone."""
    w = 2.0 * np.pi * f
    k = w / V_P
    x = np.linspace(0.0, L, 200)
    phase = -k * x  # phase at t = 0
    fig, ax = plt.subplots(figsize=(8, 5))
    ax.plot(x * 1e6, phase, lw=1.5)
    ax.set_xlabel("position [um]"); ax.set_ylabel("phase [rad]"); ax.set_title("Phase vs position (CW)")
    tau_sec = L / N
    dphi = w * tau_sec
    ax2 = ax.twinx()
    ax2.plot([0.0, N], [dphi, dphi], "r--", label="dphi/dsection = w*tau")
    fig.tight_layout()
    fig.savefig(path, dpi=140)
    plt.close(fig)


def plot_standing_waves(path, Z_Ls=(20.0, 50.0, 100.0, 200.0, 500.0, 1000.0, np.inf),
                        f=1e9, L=0.5, V_s=1.0):
    fig, ax = plt.subplots(figsize=(8, 5))
    for Z_L in Z_Ls:
        x, V, Vf, Vb = standing_wave_pattern(V_s, 50.0, Z_L, f, L)
        label = f"Z_L={Z_L:.0f}" if np.isfinite(Z_L) else "Z_L=inf"
        ax.plot(x * 1e6, V.real * 1e6, lw=1.2, label=f"{label} (SWR {swr(Z_L):.2f})")
    ax.set_xlabel("position [um]"); ax.set_ylabel("V(x) [V]"); ax.set_title("Standing-wave / spatial patterns")
    ax.legend(fontsize=8); ax.grid(alpha=0.3)
    fig.tight_layout()
    fig.savefig(path, dpi=140)
    plt.close(fig)


def plot_propagation_delay(path, cable_rows=None):
    """Propagation delay through the line / loop vs cable length & frequency."""
    fig, ax = plt.subplots(figsize=(8, 4))
    if cable_rows is not None:
        Ls = [r["L"] for r in cable_rows]
        Tdel = [r["period"] for r in cable_rows]
        ax.plot(Ls, Tdel, "o-", label="ring loop delay T = N*tau_stage")
    ax.set_xlabel("cable length L [m]"); ax.set_ylabel("delay [s]"); ax.set_title("Propagation delay")
    ax.legend(); ax.grid(alpha=0.3)
    fig.tight_layout()
    fig.savefig(path, dpi=140)
    plt.close(fig)


def plot_energy(path, E_line=None, E_ring=None):
    fig, ax = plt.subplots(figsize=(8, 4))
    if E_line is not None:
        ax.plot(E_line, lw=1.5, label="line stored energy")
    if E_ring is not None:
        ax.plot(E_ring, lw=1.5, label="ring stored energy")
    ax.set_xlabel("time [s]"); ax.set_ylabel("E [J]"); ax.set_title("Stored energy vs time")
    ax.legend(); fig.tight_layout()
    fig.savefig(path, dpi=140)
    plt.close(fig)


def plot_velocities(path, f_values=(0.1e9, 1e9, 10e9), beta2=0.0):
    fig, ax = plt.subplots(figsize=(8, 5))
    for f in f_values:
        w = 2.0 * np.pi * f
        v_p, v_g = dispersion(w, beta2)
        ax.plot([f / 1e9], [v_p], "o-", label=f"v_p(f={f / 1e9:.0f} GHz) = {v_p:.3e}")
        ax.plot([f / 1e9], [v_g], "s--", label=f"v_g(f={f / 1e9:.0f} GHz) = {v_g:.3e}")
    ax.set_xlabel("frequency [GHz]"); ax.set_ylabel("velocity [m/s]"); ax.set_title("Phase vs group velocity")
    ax.set_yscale("log"); ax.legend(); ax.grid(alpha=0.3)
    fig.tight_layout()
    fig.savefig(path, dpi=140)
    plt.close(fig)


def plot_energy_per_operation(path, rows):
    """Energy per logic operation for the resonator-based ring logic gate."""
    fig, ax = plt.subplots(figsize=(7, 4))
    gains = [r["gain"] for r in rows]
    E_ops = [r["E_op"] for r in rows]
    E_sup = [r["E_supply_op"] for r in rows]
    ax.bar([str(g) for g in gains], E_ops, alpha=0.6, label="E per operation (stored)")
    ax.bar([str(g) for g in gains], E_sup, alpha=0.4, label="E per operation (supply, eff. 0.92)")
    ax.set_xlabel("feedback gain"); ax.set_ylabel("E [J]"); ax.set_title("Resonator logic: energy per operation")
    ax.legend(); ax.grid(alpha=0.3)
    fig.tight_layout()
    fig.savefig(path, dpi=140)
    plt.close(fig)


def plot_adiabatic(path, rows):
    """Adiabatic vs non-adiabatic energy per operation."""
    fig, ax = plt.subplots(figsize=(7, 4))
    labels = ["non-adiabatic" if not r.get("adiabatic") else "adiabatic" for r in rows]
    E_ops = [r["E_op"] for r in rows]
    ax.bar(labels, E_ops, alpha=0.6)
    ax.set_xlabel("operating mode"); ax.set_ylabel("E per operation [J]")
    ax.set_title("Adiabatic vs non-adiabatic energy per operation")
    ax.grid(alpha=0.3)
    fig.tight_layout()
    fig.savefig(path, dpi=140)
    plt.close(fig)


def plot_combined_benchmark(path, normal, combined):
    """Combined-state (2-bit) vs normal logic: energy per bit benchmark."""
    fig, ax = plt.subplots(figsize=(7, 4))
    labels = [normal["label"], combined["label"]]
    E_bits = [normal["E_per_op"] / normal["bits_per_op"], combined["E_per_op"] / combined["bits_per_op"]]
    ax.bar(labels, E_bits, alpha=0.6)
    ax.set_xlabel("design"); ax.set_ylabel("energy per bit [J]"); ax.set_title("Normal vs combined-state logic: energy per bit")
    ax.grid(alpha=0.3)
    fig.tight_layout()
    fig.savefig(path, dpi=140)
    plt.close(fig)


def plot_multiexit_performance(path, normal_gate, multi_exit):
    """Multi-exit roundabout vs normal gate: performance comparison."""
    fig, ax = plt.subplots(figsize=(8, 5))
    metrics = [
        ("f [Hz]", normal_gate.f, multi_exit.f, "frequency"),
        ("T [s]", normal_gate.T, multi_exit.T, "delay"),
        ("E [J]", normal_gate.stored_energy(), multi_exit.E, "energy"),
        ("P [W]", normal_gate.switching_power(), multi_exit.P, "power"),
        ("E_per_bit [J]", normal_gate.stored_energy(), multi_exit.E / max(multi_exit.num_exits, 1), "energy_per_bit"),
    ]
    for label, n_val, m_val, name in metrics:
        ax.bar([label, label + " (multi)"], [n_val, m_val], alpha=0.6)
    ax.set_ylabel("value")
    ax.set_title("Multi-exit roundabout vs normal gate performance")
    ax.grid(alpha=0.3)
    fig.tight_layout()
    fig.savefig(path, dpi=140)
    plt.close(fig)


def plot_normalized_benchmark(path, bench):
    """Final normalized benchmark: energy per useful bit, per instruction, throughput."""
    design_keys = ["normal", "combined", "mirror", "full", "persistent",
                   "mirror_persistent", "full_persistent"]
    designs = [bench[k] for k in design_keys if k in bench]
    fig, (ax, ax2) = plt.subplots(1, 2, figsize=(11, 4.5))
    labels = [d["label"] for d in designs]
    E_bits = [d["E_per_useful_bit"] for d in designs]
    thru = [d["throughput_bits_per_s"] for d in designs]
    colors = ["#4C72B0", "#55A868", "#9467BD", "#C44E52", "#8C564B", "#17BECF", "#E971C2"]
    ax.bar(labels, E_bits, alpha=0.6, color=colors[:len(designs)])
    ax.set_xlabel("design"); ax.set_ylabel("energy per useful bit [J]")
    ax.set_title("Normalized benchmark: energy per useful bit")
    ax.grid(alpha=0.3)
    ax2.plot(labels, thru, "o-", color="#4C72B0")
    ax2.set_xlabel("design"); ax2.set_ylabel("throughput [bits/s]")
    ax2.set_title("Normalized benchmark: throughput")
    ax2.grid(alpha=0.3)
    for a in (ax, ax2):
        a.tick_params(axis="x", rotation=15)
    fig.tight_layout()
    fig.savefig(path, dpi=140)
    plt.close(fig)


def plot_recovery_sweep(path, rows):
    """Recovery efficiency sweep: external energy injected per useful bit vs recovery."""
    recoveries = [r["recovery"] for r in rows]
    E_inj = [r["E_injected_per_op"] for r in rows]
    thru = [r["throughput_bits_per_s"] for r in rows]
    fig, (ax, ax2) = plt.subplots(1, 2, figsize=(11, 4.5))
    ax.bar(["%.0f%%" % (100.0 * r) for r in recoveries], E_inj, alpha=0.6, color="#4C72B0")
    ax.set_xlabel("recovery efficiency"); ax.set_ylabel("E injected per op [J]")
    ax.set_title("Persistent-energy recovery sweep: external energy injected per op (1000 logical ops)")
    ax.grid(alpha=0.3)
    ax2.plot(["%.0f%%" % (100.0 * r) for r in recoveries], thru, "o-", color="#55A868")
    ax2.set_xlabel("recovery efficiency"); ax2.set_ylabel("throughput [bits/s]")
    ax2.set_title("Persistent-energy recovery sweep: throughput")
    ax2.grid(alpha=0.3)
    for a in (ax, ax2):
        a.tick_params(axis="x", rotation=15)
    fig.tight_layout()
    fig.savefig(path, dpi=140)
    plt.close(fig)
