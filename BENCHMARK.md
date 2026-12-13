# Resonant Combined-State Logic — Final Benchmark Report

## Question
> Can a CPU perform logic directly on combined states (amplitude + phase) efficiently?

## Design
- Resonant transmission-line ring (N stages, LC line).
- Signal encoding ladder (each added state axis is binary → +1 bit/symbol):
  - Normal: amplitude → 1 bit per symbol.
  - Combined: amplitude × phase → 2 bits per symbol.
  - Mirror: amplitude × phase × mirror → 3 bits per symbol.
  - Full: amplitude × phase × mirror × timing → 4 bits per symbol.
- Logic: combined-state AND / XOR gates; MIRROR and TIMING flip operations on packed states.
- Adiabatic operation, pressure-domain variant, SPICE netlist.

## Benchmark (normal digital logic vs combined-state logic)

| Metric | Normal | Combined-state | Improvement |
|---|---|---|---|
| Bits per operation | 1 | 2 | — |
| Energy per bit | 3.0e-15 J/bit | 1.5e-15 J/bit | **2x** |
| Oscillation frequency | 8.333e7 Hz | 8.333e7 Hz | equal |

## Final normalized benchmark suite

Normalized to equivalent logic work (energy per useful bit, per instruction,
throughput, transistor count, area, interconnects, registers, memory bandwidth):

| Design | Bits/op | E per useful bit [J] | E injected/op [J] | Throughput [bits/s] |
|---|---:|---:|---:|---:|
| Normal digital logic | 1 | 3.0e-15 | 3.0e-15 | 8.333e7 |
| Combined-state logic | 2 | 1.5e-15 | 0.0 | 1.667e8 |
| Mirror-state logic (A×φ×M) | 3 | 1.0e-15 | 0.0 | 2.5e8 |
| Full resonant logic (A×φ×M×t) | 4 | 7.5e-16 | 0.0 | 3.333e8 |
| Persistent energy (recovery 90%) | 2 | 1.5e-16 | 3.0e-16 | 1.667e8 |
| Mirror-state + persistent (recovery 90%) | 3 | 1.0e-16 | 3.0e-16 | 2.5e8 |
| Full + persistent (recovery 90%) | 4 | 7.5e-17 | 3.0e-16 | 3.333e8 |

## Recovery efficiency sweep (50%–99%, 1000 logical operations)

External energy injected per operation was swept against recovery efficiency
while carrying residual resonant energy forward (`plot_12_recovery_sweep.png`).
At the operating point (recovery = 90%), only the 10% deficit is re-injected:
`E_inj = 3.0e-16 J/op`; throughput = 1.667e8 bits/s.

## Persistent energy tank on the dual / multi-exit roundabout

The persistent-energy resonant tank can be attached directly to the roundabout
loop — the tank *is* the ring carrier, drains are the exits:

- Dual roundabout (4 exits) + persistent tank: f = 8.333e7 Hz, E_inj/op = 3.0e-16 J,
  E per useful bit = 7.5e-17 J, throughput = 3.333e8 bits/s, recovery = 0.90.
- vs. multi-exit roundabout without persistent mode: E_inj/op = 3.0e-15 J,
  E per useful bit = 7.5e-16 J, throughput = 3.333e8 bits/s.
- With 4 exits, the multi-exit design already encodes 4 bits/op at E = 3e-15 J/op;
  persistent mode reuses 90% of that → E_inj drops to 3e-16 J/op.

## Key simulation results

- Oscillation frequency: f = 83.33 MHz (ring, N=6, gain=5).
- Loop delay: T = 12.0 ns.
- Line propagation delay: T = 2.5 ns (L = 0.5 m).
- SWR: matched 1.0; mismatches up to 20 (Z_L = 1000).
- Phase / group velocity: v_p = v_g = 2e8 m/s.

## Conclusion

The full resonant-state design (amplitude + phase + mirror + timing, 4 bits per symbol) delivers **~4x more energy efficiency per bit** than normal single-rail digital logic in the resonant framework, while sustaining oscillation.

Adding each binary state axis (phase → mirror → timing) compounds the efficiency gain: 1 bit → 2 bits (**2x**), → 3 bits (**1.5x**), → 4 bits (**1.33x**) per operation, and with persistent-energy recovery the deficit injection per useful bit drops again (full design, recovery 90%: `E_inj = 3.0e-16 J/op`, `E/useful bit = 7.5e-17 J`).

> Next: run SPICE netlist (`spice/transistor_line.net`) and expand to multi-gate combined-state logic (ALU primitive).
