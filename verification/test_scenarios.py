"""Closed-loop scenarios: controller and battery model run together.

These inject faults into a running system instead of setting inputs directly,
to show that the requirements still hold when the plant reacts to the controller.
"""

import pytest

from sim.battery import Battery
from sim.controller import BESSController, Inputs, CYCLE_S


def simulate(battery, seconds, setpoint_kw, on_step=None):
    """Run controller and battery together. Returns the controller outputs."""
    ctrl = BESSController()
    outputs, cmd = [], 0.0
    for i in range(round(seconds / CYCLE_S)):
        if on_step:
            on_step(i, battery)
        out = ctrl.step(Inputs(ems_start=(i == 0), ems_setpoint_kw=setpoint_kw,
                               soc=battery.soc, cell_temp=battery.temperature_reading(),
                               measured_power_kw=cmd))
        cmd = out.inverter_setpoint_kw
        battery.step(cmd, out.cooling_demand, CYCLE_S)
        outputs.append(out)
    return outputs


@pytest.mark.req("SR-007")
@pytest.mark.req("SR-009")
def test_full_power_discharge_never_empties_below_soc_floor():
    battery = Battery(soc=20.0)
    out = simulate(battery, 1200, setpoint_kw=1000)
    assert battery.soc >= 10.0
    # Linear derating only approaches the floor: power fades as SoC nears 10 %
    # instead of stopping at it. See sim/README.md, "Findings".
    assert out[-1].inverter_setpoint_kw < 100


@pytest.mark.req("SR-026")
def test_sensor_dropout_during_operation_halves_power():
    battery = Battery()

    def fail_sensor(i, b):
        b.sensor_failed = i >= 100          # sensor fails after 10 s

    out = simulate(battery, 20, setpoint_kw=1000, on_step=fail_sensor)
    assert out[90].inverter_setpoint_kw == 1000
    assert out[-1].inverter_setpoint_kw == 500


@pytest.mark.req("SR-024")
def test_hvac_overwhelmed_leads_to_emergency():
    battery = Battery(cell_temp=59.0, ambient=62.0)   # container hotter than the cells can stand
    out = simulate(battery, 600, setpoint_kw=1000)
    assert out[-1].mode == "Emergency"
    assert out[-1].inverter_setpoint_kw == 0
    assert out[-1].breaker_open