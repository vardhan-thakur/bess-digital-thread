"""Run three simulation scenarios and save the plots to docs/figures/.

Usage:
    python tools/plot_scenarios.py
"""

from pathlib import Path
import sys

import matplotlib
matplotlib.use("Agg")                      # write files, no window
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from sim.battery import Battery                     # noqa: E402
from sim.controller import BESSController, Inputs, CYCLE_S  # noqa: E402

OUT = ROOT / "docs" / "figures"
MODES = ["Standby", "Normal", "Maintenance", "Emergency"]


def closed_loop(battery, seconds, setpoint_kw, events=None):
    """Controller and battery together. events(i) may return extra input signals."""
    ctrl = BESSController()
    log = {k: [] for k in ("t", "soc", "temp", "power", "breaker", "mode")}
    cmd = 0.0
    for i in range(round(seconds / CYCLE_S)):
        extra = events(i) if events else {}
        out = ctrl.step(Inputs(ems_start=(i == 0), ems_setpoint_kw=setpoint_kw,
                               soc=battery.soc, cell_temp=battery.temperature_reading(),
                               measured_power_kw=cmd, **extra))
        cmd = out.inverter_setpoint_kw
        battery.step(cmd, out.cooling_demand, CYCLE_S)
        for key, val in (("t", ctrl.t), ("soc", battery.soc), ("temp", battery.cell_temp),
                         ("power", cmd), ("breaker", out.breaker_open), ("mode", out.mode)):
            log[key].append(val)
    return log


def soc_derating():
    log = closed_loop(Battery(soc=20.0), 1500, setpoint_kw=1000)
    t_min = [t / 60 for t in log["t"]]
    fig, (ax1, ax2) = plt.subplots(2, 1, sharex=True, figsize=(8, 5))
    ax1.plot(t_min, log["soc"])
    ax1.axhline(15, ls="--", c="grey", lw=0.8)
    ax1.axhline(10, ls="--", c="red", lw=0.8)
    ax1.text(t_min[-1], 15.3, "derating starts (SR-007)", ha="right", fontsize=8)
    ax1.text(t_min[-1], 10.3, "floor (SR-009)", ha="right", fontsize=8, color="red")
    ax1.set_ylabel("State of charge [%]")
    ax2.plot(t_min, log["power"])
    ax2.set_ylabel("Discharge power [kW]")
    ax2.set_xlabel("Time [min]")
    fig.suptitle("Full-power discharge from 20 % SoC: power fades towards the floor")
    fig.tight_layout()
    fig.savefig(OUT / "soc_derating.png", dpi=150)
    plt.close(fig)


def emergency_sequence():
    fire_at = 20   # cycles, i.e. 2.0 s
    log = closed_loop(Battery(), 4.0, setpoint_kw=1000,
                      events=lambda i: {"fire_alarm": i >= fire_at})
    t = log["t"]
    fig, axes = plt.subplots(3, 1, sharex=True, figsize=(8, 5))
    axes[0].step(t, log["power"], where="post")
    axes[0].set_ylabel("Power [kW]")
    axes[1].step(t, [int(b) for b in log["breaker"]], where="post", color="tab:orange")
    axes[1].set_yticks([0, 1], ["closed", "open"])
    axes[1].set_ylabel("Breaker")
    axes[2].step(t, [MODES.index(m) for m in log["mode"]], where="post", color="tab:red")
    axes[2].set_yticks(range(len(MODES)), MODES)
    axes[2].set_xlabel("Time [s]")
    for ax in axes:
        ax.axvline(t[fire_at], ls="--", c="grey", lw=0.8)
    axes[0].text(t[fire_at] + 0.05, 800, "fire alarm", fontsize=8)
    fig.suptitle("Fire alarm: power to zero (SR-020) before the breaker opens (SR-021)")
    fig.tight_layout()
    fig.savefig(OUT / "emergency_sequence.png", dpi=150)
    plt.close(fig)


def thermal_runaway_guard():
    log = closed_loop(Battery(cell_temp=40.0, ambient=62.0), 700, setpoint_kw=1000)
    t_min = [t / 60 for t in log["t"]]
    fig, (ax1, ax2) = plt.subplots(2, 1, sharex=True, figsize=(8, 5))
    ax1.plot(t_min, log["temp"], color="tab:red")
    for limit, label in ((45, "power halved (SR-013)"), (55, "charging stopped (SR-014)"),
                         (60, "Emergency (SR-024)")):
        ax1.axhline(limit, ls="--", c="grey", lw=0.8)
        ax1.text(t_min[0], limit + 0.4, label, fontsize=8)
    ax1.set_ylabel("Cell temperature [°C]")
    ax2.plot(t_min, log["power"])
    ax2.set_ylabel("Discharge power [kW]")
    ax2.set_xlabel("Time [min]")
    fig.suptitle("Container too hot for the HVAC: power steps down, then the unit trips")
    fig.tight_layout()
    fig.savefig(OUT / "thermal_scenario.png", dpi=150)
    plt.close(fig)


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    soc_derating()
    emergency_sequence()
    thermal_runaway_guard()
    print(f"Wrote 3 figures to {OUT.relative_to(ROOT)}")


if __name__ == "__main__":
    main()