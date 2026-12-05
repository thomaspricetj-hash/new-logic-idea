"""CLI entry point for the resonant transmission-line circuit simulation."""

from __future__ import annotations

from resonant_line_sim import run as _run


if __name__ == "__main__":
    result = _run.run_all()
    print("Figures written to /d/test1/plots/")
