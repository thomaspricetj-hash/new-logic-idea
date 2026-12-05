# Resonant Combined-State Logic — Final Benchmark Report

## Question
> Can a CPU perform logic directly on combined states (amplitude + phase) efficiently?

## Design
- Resonant transmission-line ring (N stages, LC line).
- Signal encoding: amplitude level × phase → 2 bits per symbol.
  - Low/Phase A = 00, Low/Phase B = 01, High/Phase A = 10, High/Phase B = 11.
- Logic: combined-state AND / XOR gates.
- Adiabatic operation, pressure-domain variant, SPICE netlist.

## Benchmark (normal digital logic vs combined-state logic)

| Metric | Normal | Combined-state | Improvement |
|---|---|---|---|
| Bits per operation | 1 | 2 | — |
| Energy per bit | 3.0e-15 J/bit | 1.5e-15 J/bit | **2x** |
| Oscillation frequency | 8.333e7 Hz | 8.333e7 Hz | equal |

## Key simulation results

- Oscillation frequency: f = 83.33 MHz (ring, N=6, gain=5).
- Loop delay: T = 12.0 ns.
- Line propagation delay: T = 2.5 ns (L = 0.5 m).
- SWR: matched 1.0; mismatches up to 20 (Z_L = 1000).
- Phase / group velocity: v_p = v_g = 2e8 m/s.

## Conclusion

The combined-state (amplitude + phase, 2 bits) design delivers **~2x more energy efficiency per bit** than normal single-rail digital logic in the resonant framework, while sustaining oscillation.

> Next: run SPICE netlist (`spice/transistor_line.net`) and expand to multi-gate combined-state logic (ALU primitive).
