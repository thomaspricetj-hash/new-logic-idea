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
    from .logic import RoundaboutGate as _RG, RingOscillator as _RO
    _ro = _RO(6, 8e-9, 2e-9, 5.0, 1.0, 1e-15)
    _rg = _RG(6, 8e-9, 2e-9, 5.0, 1.0, 1e-15, 1, "open")
    plots.plot_multiexit_performance(f"{PLOTS_DIR}/plot_10_multiexit.png", _ro, _rg)

    bench_norm = engine.normalized_benchmark(6, 8e-9, 2e-9, 5.0, 1.0, 1e-15)
    recovery_rows = engine.normalized_recovery_sweep(recoveries=(0.5, 0.7, 0.8, 0.9, 0.95, 0.99))
    plots.plot_normalized_benchmark(f"{PLOTS_DIR}/plot_11_normalized_benchmark.png", bench_norm)
    plots.plot_recovery_sweep(f"{PLOTS_DIR}/plot_12_recovery_sweep.png", recovery_rows)
    print("Normalized benchmark (normal / combined / mirror / full / persistent):")
    for d in (bench_norm["normal"], bench_norm["combined"], bench_norm["mirror"], bench_norm["full"],
              bench_norm["persistent"], bench_norm["mirror_persistent"], bench_norm["full_persistent"]):
        print("  %-34s E/useful bit=%.3e J, E/instr=%.3e J, E_inj/op=%.3e J, f=%.3e Hz, thr=%.3e bits/s"
              % (d["label"], d["E_per_useful_bit"], d["E_per_instruction"], d["E_injected_per_op"], d["f"], d["throughput_bits_per_s"]))

    from .logic import logic_gate, combined_logic_network, RoundaboutGate, pack_state, capacity_bits
    rb = RoundaboutGate(6, 8e-9, 2e-9, 5.0, 1.0, 1e-15, 1, "open")
    print("Roundabout gate (baseline-equivalent): f=%.3e Hz, T=%.3e s, E=%.3e J, P=%.3e W" % (rb.f, rb.T, rb.E, rb.P))
    base_f = 8.333333333333333e+07; base_T = 1.2e-08; base_E = 3.0000000000000002e-15; base_P = 2.5e-07
    print("Roundabout comparison vs baseline (equal params):")
    print("  switching f: %.3e vs %.3e Hz" % (base_f, rb.f))
    print("  delay T: %.3e vs %.3e s" % (base_T, rb.T))
    print("  energy: %.3e vs %.3e J" % (base_E, rb.E))
    print("  power: %.3e vs %.3e W" % (base_P, rb.P))
    leak_base = base_N * base_V2 / 1e5 if False else 0.0
    print("  leakage: n/a vs %.3e W" % (rb.ring.leakage_power() if hasattr(rb, 'ring') else 0.0))
    print("Combined-state logic network (AND then XOR):", combined_logic_network([("AND", 3, 2), ("XOR", 2, 3)], (3, 2, 3, 0)))
    print("Full-state (A, phi, M, t) design: capacity = %.1f bits/symbol (2 x 2 x 2 x 2)" % capacity_bits(2, 2, 2, 2))
    print("Full-state logic MIRROR flip: packed=%d -> %d" % (pack_state(1, 1, 0, 0), logic_gate("MIRROR", pack_state(1, 1, 0, 0), pack_state(1, 1, 0, 0))))
    print("Full-state logic TIMING flip: packed=%d -> %d" % (pack_state(1, 1, 0, 0), logic_gate("TIMING", pack_state(1, 1, 0, 0), pack_state(1, 1, 0, 0))))
    from .engine import compare_techs
    techs = compare_techs()
    for k, v in techs.items():
        print("Tech %s: f=%.3e Hz, T=%.3e s, E=%.3e J, P=%.3e W" % (v["label"], v["f"], v["T"], v["E"], v["P"]))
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

    _rg_pers = RoundaboutGate(6, 8e-9, 2e-9, 5.0, 1.0, 1e-15, 4, "open", persistent=True)
    print("Dual roundabout (4 exits) + persistent tank: f=%.3e Hz, E_inj/op=%.3e J, E/useful bit=%.3e J, thr=%.3e bits/s, recovery=%.2f"
          % (_rg_pers.f, _rg_pers.E_injected_per_op, _rg_pers.E_per_useful_bit, _rg_pers.throughput_bits_per_s, _rg_pers.recovery))
    from .logic import MultiExitRoundabout as _MEX
    _mex_pers = _MEX(6, 8e-9, 2e-9, 5.0, 1.0, 1e-15, exits=(1, 2, 3, 4), persistent=True)
    print("Multi-exit roundabout (4 exits) + persistent tank: E_inj/op=%.3e J, E/useful bit=%.3e J, thr=%.3e bits/s, recovery=%.2f"
          % (_mex_pers.E_injected_per_op, _mex_pers.E_per_useful_bit, _mex_pers.throughput_bits_per_s, _mex_pers.recovery))

    return {"ts": ts, "V_L": V_L, "I_L": I_L, "E": E, "ring": ring,
            "cable_rows": cable_rows, "gain_rows": gain_rows, "mismatch_rows": mismatch_rows,
            "normalized_benchmark": bench_norm, "recovery_sweep": recovery_rows}
