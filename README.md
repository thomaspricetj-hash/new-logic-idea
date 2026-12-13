# Resonant Digital Circuit Simulation — Transistor-Driven Transmission Lines

Python simulation of a transistor (CMOS-inverter) driven ring oscillator that
propagates signals through networks of transmission lines, inductors and
capacitors — extended with adiabatic operation, pressure-domain logic, and a
multi-state (amplitude + phase + mirror + timing) logic architecture.

## Physics implemented

- **Transmission line**: characteristic impedance `Z0 = 50 Ω`, phase velocity
  `V_P = 2e8 m/s`. Round-trip delay `T = L / V_P`.
- **Reflections**: `Γ_L = (Z_L − Z0)/(Z_L + Z0)`, `Γ_s = (Z_s − Z0)/(Z_s + Z0)`;
  standing-wave ratio `SWR = (1 + |Γ_L|)/(1 − |Γ_L|)`.
- **Step-response bounce algebra** for load voltage/current.
- **Dispersion**: `k(ω) = (ω/V_P)(1 + β2·ω²)`; phase velocity `v_p = ω/k`,
  group velocity `v_g = dω/dk`.
- **Ring oscillator**: N-stage loop, `T = N·τ_stage`, `f = 1/T`.
- **Adiabatic mode**, **pressure-domain logic**, **combined-state logic**.
- **Multi-state logic**: amplitude × phase × mirror × timing → up to 4 bits per symbol
  (normal / combined / mirror / full), each added binary state axis adding +1 bit/symbol.

## Figures (`/d/test1/plots/`)

| Figure | Content |
|---|---|
| `plot_01_amplitude_vs_time.png` | Amplitude vs time, stored energy |
| `plot_02_phase_vs_position.png` | Phase vs position, `ωτ` per section |
| `plot_03_standing_waves.png` | Standing-wave patterns vs load |
| `plot_04_energy.png` | Stored energy vs time |
| `plot_05_velocity_phase_vs_group.png` | Phase vs group velocity |
| `plot_06_propagation_delay.png` | Propagation delay vs length |
| `plot_07_energy_per_operation.png` | Resonator logic: energy per op (stored vs supply) |
| `plot_08_adiabatic_energy.png` | Adiabatic vs non-adiabatic energy per op |
| `plot_09_combined_benchmark.png` | Normal vs combined-state logic: energy per bit |
| `plot_10_multiexit.png` | Multi-exit roundabout vs normal gate performance |
| `plot_11_normalized_benchmark.png` | Normalized benchmark: energy per useful bit / throughput (normal / combined / mirror / full / persistent) |
| `plot_12_recovery_sweep.png` | Persistent-energy recovery sweep (50–99% recovery, 1000 logical ops) |

## Benchmark: normal / combined / mirror / full / persistent logic

```
Benchmark normal / combined / mirror / full / persistent:
  normal:         E/useful bit=3.000e-15 J, E/instr=3.000e-15 J, E_inj/op=3.000e-15 J, f=8.333e+07 Hz, thr=8.333e+07 bits/s
  combined:       E/useful bit=1.500e-15 J, E/instr=1.500e-15 J, E_inj/op=0.000e+00 J, f=8.333e+07 Hz, thr=1.667e+08 bits/s
  mirror:         E/useful bit=1.000e-15 J, E/instr=1.000e-15 J, E_inj/op=0.000e+00 J, f=8.333e+07 Hz, thr=2.500e+08 bits/s
  full:           E/useful bit=7.500e-16 J, E/instr=7.500e-16 J, E_inj/op=0.000e+00 J, f=8.333e+07 Hz, thr=3.333e+08 bits/s
  persistent (recovery 90%): E/useful bit=1.500e-16 J, E/instr=1.500e-16 J, E_inj/op=3.000e-16 J, f=8.333e+07 Hz, thr=1.667e+08 bits/s
  mirror + persistent (recovery 90%): E/useful bit=1.000e-16 J, E/instr=1.000e-16 J, E_inj/op=3.000e-16 J, f=8.333e+07 Hz, thr=2.500e+08 bits/s
  full + persistent (recovery 90%): E/useful bit=7.500e-17 J, E/instr=7.500e-17 J, E_inj/op=3.000e-16 J, f=8.333e+07 Hz, thr=3.333e+08 bits/s
```

- Full multi-state design encodes **4 bits per symbol** (amplitude × phase × mirror × timing).
- Result: **4× improvement in energy efficiency per bit** vs normal digital logic (3.0e-15 → 7.5e-16 J/bit).
- Mirror design encodes **3 bits per symbol** (amplitude × phase × mirror) → **1.5× improvement** over combined-state logic (+50% information density).
- Persistent-energy mode reuses residual resonant energy (recovery 90%), injecting only the deficit (3.0e-16 J/op).

## How to run

```bash
python /d/test1/run_simulation.py
```

- Generates all 12 figures in `/d/test1/plots/`.
- Runs sweeps and prints the **benchmark**.

## How the benchmark was designed

- Normal logic: 1 bit per loop operation, energy per bit = `E_op / 1`.
- Combined logic: 2 bits per loop operation, energy per bit = `E_op / 2`.
- Mirror logic: 3 bits per loop operation, energy per bit = `E_op / 3`.
- Full logic: 4 bits per loop operation, energy per bit = `E_op / 4`.
- Same resonant frequency and energy → each added binary state axis adds +1 bit/op;
  combined design shows 2× better J/bit, mirror 1.5×, full 1.33× vs normal.
- Normalized suite adds energy per instruction, throughput, transistor/area/
  interconnect /register /memory-bandwidth normalization to equivalent logic work.
- Recovery sweep runs 1000 logical operations at recovery efficiencies
  50%–99% and reports external energy injected per useful bit.

## SPICE / ngspice (advanced version)

```bash
ngspice -b /d/test1/spice/transistor_line.net
```
