"""Verification of communication loss, emergencies, maintenance and diagnostics: N-06 to N-11."""

import pytest

from sim.controller import BESSController, Inputs
from verification.helpers import run, started, cycles


def in_emergency(**trigger):
    """A controller running at 1000 kW that is then hit by an emergency trigger."""
    ctrl = started()
    run(ctrl, 1.0, ems_setpoint_kw=1000)
    return ctrl, run(ctrl, 2.0, ems_setpoint_kw=1000, **trigger)


# ---------------- N-06: EMS communication loss ----------------
@pytest.mark.req("SR-016")
def test_power_zero_within_200ms_after_5s_ems_silence():
    ctrl = started()
    out = run(ctrl, 6.0, ems_setpoint_kw=1000, ems_message=False)
    timeout_at = next(i for i, o in enumerate(out) if o.report["timestamp"] - 0.1 >= 5.0)
    assert all(o.inverter_setpoint_kw == 1000 for o in out[:cycles(4.5)]), "stopped too early"
    assert out[timeout_at + cycles(0.2) - 1].inverter_setpoint_kw == 0


@pytest.mark.req("SR-017")
def test_standby_within_1s_after_comms_loss():
    ctrl = started()
    out = run(ctrl, 6.0, ems_setpoint_kw=1000, ems_message=False)
    zero_at = next(i for i, o in enumerate(out) if o.inverter_setpoint_kw == 0)
    assert any(o.mode == "Standby" for o in out[zero_at:zero_at + cycles(1.0)])


@pytest.mark.req("SR-018")
def test_no_automatic_restart_when_ems_returns():
    ctrl = started()
    run(ctrl, 6.0, ems_setpoint_kw=1000, ems_message=False)
    out = run(ctrl, 2.0, ems_setpoint_kw=1000, ems_message=True)
    assert all(o.inverter_setpoint_kw == 0 for o in out)


# ---------------- N-07: fire ----------------
@pytest.mark.req("SR-019")
def test_fire_alarm_enters_emergency_within_100ms():
    _, out = in_emergency(fire_alarm=True)
    assert out[0].mode == "Emergency"


@pytest.mark.req("SR-020")
def test_emergency_sets_power_to_zero_within_200ms():
    _, out = in_emergency(fire_alarm=True)
    assert out[cycles(0.2) - 1].inverter_setpoint_kw == 0


@pytest.mark.req("SR-021")
def test_breaker_opens_within_500ms_after_power_is_zero():
    _, out = in_emergency(fire_alarm=True)
    open_at = next(i for i, o in enumerate(out) if o.breaker_open)
    assert open_at < cycles(0.5)
    assert out[open_at - 1].inverter_setpoint_kw == 0, "breaker opened under load"


@pytest.mark.req("SR-022")
def test_emergency_cause_reported_within_1s():
    _, out = in_emergency(fire_alarm=True)
    assert any(o.report["emergency_cause"] == "fire alarm" for o in out[:cycles(1.0)])


@pytest.mark.req("SR-023")
def test_ems_setpoints_rejected_in_emergency():
    _, out = in_emergency(fire_alarm=True)
    assert all(o.inverter_setpoint_kw == 0 for o in out)


# ---------------- N-08: thermal runaway ----------------
@pytest.mark.req("SR-024")
def test_over_60_degc_enters_emergency_within_100ms():
    _, out = in_emergency(cell_temp=61)
    assert out[0].mode == "Emergency"
    assert out[0].report["emergency_cause"] == "cell over-temperature"


@pytest.mark.req("SR-025")
def test_full_cooling_requested_above_35_degc():
    out = run(started(), 5.0, cell_temp=36)
    assert out[0].cooling_demand == 1.0


@pytest.mark.req("SR-026")
def test_missing_temperature_reading_halves_power_after_2s():
    out = run(started(), 3.0, ems_setpoint_kw=1000, cell_temp=None)
    assert out[cycles(1.5)].inverter_setpoint_kw == 1000, "reduced before the 2 s delay"
    assert out[-1].inverter_setpoint_kw == 500


@pytest.mark.req("SR-026")
def test_out_of_range_temperature_reading_halves_power():
    out = run(started(), 3.0, ems_setpoint_kw=1000, cell_temp=150)
    assert out[-1].inverter_setpoint_kw == 500


# ---------------- N-09: emergency stop ----------------
@pytest.mark.req("SR-027")
def test_emergency_stop_enters_emergency_within_100ms():
    _, out = in_emergency(estop=True)
    assert out[0].mode == "Emergency"


@pytest.mark.req("SR-028")
def test_reset_only_accepted_when_trigger_cleared():
    ctrl, _ = in_emergency(estop=True)
    still_pressed = run(ctrl, 0.5, estop=True, reset=True)
    assert still_pressed[-1].mode == "Emergency"
    released = run(ctrl, 0.5, estop=False, reset=True)
    assert released[-1].mode == "Standby"


# ---------------- N-10: maintenance ----------------
def in_maintenance(**signals):
    ctrl = BESSController()
    return run(ctrl, 2.0, maintenance_switch=True, **signals)


@pytest.mark.req("SR-029")
def test_maintenance_switch_enters_maintenance_within_1s():
    out = in_maintenance()
    assert out[cycles(1.0) - 1].mode == "Maintenance"


@pytest.mark.req("SR-030")
def test_no_power_in_maintenance():
    out = in_maintenance(ems_setpoint_kw=1000, ems_start=True)
    assert all(o.inverter_setpoint_kw == 0 for o in out)


@pytest.mark.req("SR-031")
def test_breaker_open_in_maintenance():
    out = in_maintenance()
    assert all(o.breaker_open for o in out)


@pytest.mark.req("SR-032")
def test_cooling_continues_in_maintenance_unless_hvac_serviced():
    assert in_maintenance(cell_temp=40)[-1].cooling_demand == 1.0
    assert in_maintenance(cell_temp=40, hvac_service_switch=True)[-1].cooling_demand == 0.0


# ---------------- N-11: diagnostics ----------------
@pytest.mark.req("SR-033")
def test_fault_report_contains_code_timestamp_and_value():
    out = run(started(), 1.0, ems_setpoint_kw=1000, cell_temp=47)
    faults = [f for o in out for f in o.report["faults"]]
    assert faults, "no fault reported within 1 s"
    assert {"code", "timestamp", "value"} <= faults[0].keys()
    assert faults[0]["value"] == 47