"""End-to-end simulation driver: experiments, sweeps and figure generation."""

from __future__ import annotations

import os

import numpy as np

from . import engine, plots
from .line import V_P, Z0, gamma_load, swr
from .ring import RingOscillator

PLOTS_DIR = "d:/test1/plots"


def run_all():
    os.makedirs(PLOTS_DIR, exist_ok=True)

    # ------------------------------------------------ line transient (transistor -> line -> load)
    L_line = 0.5
    t_end = 8.0 * L_line / V_P
    ts, V_L, I_L, E = engine.transient_line(Z_L=50.0, Z_s=1000.0, V_s=1.0, L=L_line, t_end=t_end)
    ring = RingOscillator(N_stages=6, tau_inv=8e-9, tau_line=2e-9, gain=5.0, V_sw=1.0, C_stage=1e-15)

    plots.plot_amplitude_vs_time(f"{PLOTS_DIR}/plot_01_amplitude_vs_time.png", ts, V_L, I_L, E, ring)
    plots.plot_phase_vs_position(f"{PLOTS_DIR}/plot_02_phase_vs_position.png")
    plots.plot_standing_waves(f"{PLOTS_DIR}/plot_03_standing_waves.png")
    plots.plot_energy(f"{PLOTS_DIR}/plot_04_energy.png", E_line=E, E_ring=np.array([ring.stored_energy()]))
    plots.plot_velocities(f"{PLOTS_DIR}/plot_5_velocity_phase_vs_group.png")

    # ------------------------------------------------ sweeps
    cable_rows = engine.sweep_cable_length(N=6, tau_inv=8e-9, gain=5.0, V_sw=1.0, C_stage=1e-15)
    gain_rows = engine.sweep_gain(N=6, tau_inv=8e-9, tau_line=2e-9, V_sw=1.0, C_stage=1e-15)
    mismatch_rows = engine.sweep_mismatch(Z_values=(20.0, 50.0, 100.0, 200.0, 500.0, 1000.0, np.inf))

    plots.plot_propagation_delay(f"{PLOTS_DIR}/plot_06_propagation_delay.png", cable_rows=cable_rows)
    plots.plot_energy_per_operation(f"{PLOTS_DIR}/plot_07_energy_per_operation.png",
                                    engine.sweep_energy_per_operation(6, 8e-9, 2e-9, 1.0, 1e-15, 5.0))
    plots.plot_adiabatic(f"{PLOTS_DIR}/plot_08_adiabatic_energy.png",
                          engine.sweep_energy_per_operation(6, 8e-9, 2e-9, 1.0, 1e-15, 5.0, adiabatic=True))

    bench = engine.benchmark_normal_vs_combined(6, 8e-9, 2e-9, 5.0, 1.0, 1e-15)
    print("Benchmark normal vs combined-state logic:")
    print("  normal:  %.3e J/bit, f=%.3e Hz" % (bench["normal"]["E_per_op"] / bench["normal"]["bits_per_op"], bench["normal"]["f"]))
    print("  combined: %.3e J/bit, f=%.3e Hz" % (bench["combined"]["E_per_op"] / bench["combined"]["bits_per_op"], bench["combined"]["f"]))
    plots.plot_combined_benchmark(f"{PLOTS_DIR}/plot_09_combined_benchmark.png", bench["normal"], bench["combined"])

    from .logic import logic_gate, combined_logic_network
    print("Combined-state logic network (AND then XOR):", combined_logic_network([("AND", 3, 2), ("XOR", 2, 3)], (3, 2, 3, 0)))
    for op in ("AND", "XOR"):
        table = [[(a, b, logic_gate(op, a, b)) for b in (0, 1, 2, 3)] for a in (0, 1, 2, 3)]
        print("Combined-state logic %s:" % op, table)

    print("Line transient: t_end=%.3e s" % t_end)
    print("  load V(t_end) = %.4f V, I(t_end) = %.5f A, E = %.3e J" % (V_L[-1], I_L[-1], E[-1]))
    print("  round-trip delay T = %.3e s, SWR(Z_L=50) = %.3f" % (L_line / V_P, swr(50.0)))
    for r in mismatch_rows:
        print("  mismatch Z_L=%.1f -> SWR=%.3f" % (r["Z_L"], r["swr"]))
    for r in cable_rows:
        print("  cable L=%.3f m -> f_osc = %.3e Hz, T_loop=%.3e s" % (r["L"], r["frequency"], r["period"]))
    for r in gain_rows:
        print("  gain=%g -> f_osc=%.3e Hz, T=%.3e s" % (r["gain"], r["frequency"], r["period"]))

    return {"ts": ts, "V_L": V_L, "I_L": I_L, "E": E, "ring": ring,
            "cable_rows": cable_rows, "gain_rows": gain_rows, "mismatch_rows": mismatch_rows}
