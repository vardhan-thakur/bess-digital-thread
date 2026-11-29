"""Verification of power dispatch and limits: needs N-01 to N-05."""

import pytest

from sim.controller import BESSController, Inputs
from verification.helpers import run, started, cycles


# ---------------- N-01: deliver requested power ----------------
@pytest.mark.req("SR-001")
def test_setpoint_forwarded_within_200ms():
    ctrl = started()
    out = run(ctrl, 0.2, ems_setpoint_kw=600)
    assert out[0].inverter_setpoint_kw == 600


@pytest.mark.req("SR-002")
def test_start_command_enters_normal_within_1s():
    ctrl = BESSController()
    out = run(ctrl, 1.0, ems_start=True)
    assert out[cycles(1.0) - 1].mode == "Normal"
    assert out[0].mode == "Normal"


@pytest.mark.req("SR-003")
def test_stop_command_ramps_to_zero_within_10s():
    ctrl = started()
    run(ctrl, 1.0, ems_setpoint_kw=1000)
    out = run(ctrl, 10.0, ems_setpoint_kw=1000, ems_stop=True)
    assert out[0].inverter_setpoint_kw > 0, "stepped straight to zero instead of ramping"
    assert out[-1].inverter_setpoint_kw == 0


@pytest.mark.req("SR-004")
def test_standby_within_1s_after_stop_ramp_ends():
    ctrl = started()
    run(ctrl, 1.0, ems_setpoint_kw=1000)
    out = run(ctrl, 12.0, ems_setpoint_kw=1000, ems_stop=True)
    zero_at = next(i for i, o in enumerate(out) if o.inverter_setpoint_kw == 0)
    assert any(o.mode == "Standby" for o in out[zero_at:zero_at + cycles(1.0)])


# ---------------- N-02: EMS knows real availability ----------------
@pytest.mark.req("SR-005")
def test_availability_reported_every_second():
    ctrl = started()
    out = run(ctrl, 3.0, ems_setpoint_kw=500, soc=60)
    for o in out:
        for key in ("soc", "available_charge_kw", "available_discharge_kw"):
            assert o.report[key] is not None
    times = [o.report["timestamp"] for o in out]
    assert max(b - a for a, b in zip(times, times[1:])) <= 1.0


@pytest.mark.req("SR-006")
def test_limit_reason_reported_when_setpoint_reduced():
    ctrl = started()
    out = run(ctrl, 1.0, ems_setpoint_kw=1000, soc=12.5)
    assert out[0].inverter_setpoint_kw < 1000
    assert out[0].report["limit_reason"]


# ---------------- N-03: battery lifetime ----------------
@pytest.mark.req("SR-007")
def test_discharge_derated_between_15_and_10_percent():
    assert run(started(), 0.1, ems_setpoint_kw=1000, soc=12.5)[0].inverter_setpoint_kw == pytest.approx(500)
    assert run(started(), 0.1, ems_setpoint_kw=1000, soc=10.0)[0].inverter_setpoint_kw == 0


@pytest.mark.req("SR-008")
def test_charge_derated_between_85_and_90_percent():
    assert run(started(), 0.1, ems_setpoint_kw=-1000, soc=87.5)[0].inverter_setpoint_kw == pytest.approx(-500)
    assert run(started(), 0.1, ems_setpoint_kw=-1000, soc=90.0)[0].inverter_setpoint_kw == 0


@pytest.mark.req("SR-009")
def test_no_discharge_at_or_below_10_percent():
    out = run(started(), 0.1, ems_setpoint_kw=1000, soc=8.0)
    assert out[0].inverter_setpoint_kw == 0


@pytest.mark.req("SR-010")
def test_no_charge_at_or_above_90_percent():
    out = run(started(), 0.1, ems_setpoint_kw=-1000, soc=92.0)
    assert out[0].inverter_setpoint_kw == 0


@pytest.mark.req("SR-011")
def test_charging_allowed_at_low_soc():
    out = run(started(), 0.1, ems_setpoint_kw=-1000, soc=8.0)
    assert out[0].inverter_setpoint_kw == -1000


# ---------------- N-04: warranty limits ----------------
@pytest.mark.req("SR-012")
def test_power_capped_at_1000kw_both_directions():
    assert run(started(), 0.1, ems_setpoint_kw=1500)[0].inverter_setpoint_kw == 1000
    assert run(started(), 0.1, ems_setpoint_kw=-1500)[0].inverter_setpoint_kw == -1000


@pytest.mark.req("SR-013")
def test_power_halved_above_45_degc():
    assert run(started(), 0.1, ems_setpoint_kw=1000, cell_temp=47)[0].inverter_setpoint_kw == 500
    assert run(started(), 0.1, ems_setpoint_kw=-1000, cell_temp=47)[0].inverter_setpoint_kw == -500


@pytest.mark.req("SR-014")
def test_charging_stopped_within_1s_above_55_degc():
    out = run(started(), 1.0, ems_setpoint_kw=-1000, cell_temp=56)
    assert out[-1].inverter_setpoint_kw == 0
    assert out[0].inverter_setpoint_kw == 0


# ---------------- N-05: connection capacity ----------------
@pytest.mark.req("SR-015")
def test_overshoot_at_connection_point_is_corrected():
    ctrl = started()
    early = run(ctrl, 1.0, ems_setpoint_kw=1000, measured_power_kw=1100)
    later = run(ctrl, 1.5, ems_setpoint_kw=1000, measured_power_kw=1100)
    assert early[0].inverter_setpoint_kw == 1000, "corrected before the 1 s delay"
    assert later[-1].inverter_setpoint_kw == pytest.approx(900)