# Resonant Digital Circuit Simulation — Transistor-Driven Transmission Lines

Python simulation of a transistor (CMOS-inverter) driven ring oscillator that
propagates signals through networks of transmission lines, inductors and
capacitors — extended with adiabatic operation, pressure-domain logic, and a
combined-state (amplitude + phase) logic architecture.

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

## Benchmark: normal vs combined-state logic

```
Benchmark normal vs combined-state logic:
  normal:  3.000e-15 J/bit, f=8.333e+07 Hz
  combined: 1.500e-15 J/bit, f=8.333e+07 Hz
```

- Combined-state design encodes **2 bits per symbol** (amplitude × phase).
- Result: **2× improvement in energy efficiency per bit** vs normal digital logic.

## How to run

```bash
python /d/test1/run_simulation.py
```

- Generates all 8 figures in `/d/test1/plots/`.
- Runs sweeps and prints the **benchmark**.

## How the benchmark was designed

- Normal logic: 1 bit per loop operation, energy per bit = `E_op / 1`.
- Combined logic: 2 bits per loop operation, energy per bit = `E_op / 2`.
- Same resonant frequency and energy → combined-state design shows 2× better J/bit.

## SPICE / ngspice (advanced version)

```bash
ngspice -b /d/test1/spice/transistor_line.net
```
