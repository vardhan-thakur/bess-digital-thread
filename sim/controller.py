"""BESS controller, structured like the SysML v2 model (model/structure.sysml).

Each class is one controller part. Every line that satisfies a requirement
carries its ID in a comment, so code, model and requirements trace to each other.

Sign convention: positive power = discharge, negative power = charge (kW).
"""

from collections import deque
from dataclasses import dataclass, field
from typing import Optional

CYCLE_S = 0.1                 # controller cycle time, 100 ms
RATED_KW = 1000.0             # SR-012
SOC_MIN, SOC_DERATE_LOW = 10.0, 15.0     # SR-007, SR-009
SOC_MAX, SOC_DERATE_HIGH = 90.0, 85.0    # SR-008, SR-010
TEMP_COOLING = 35.0           # SR-025
TEMP_DERATE = 45.0            # SR-013
TEMP_CHARGE_STOP = 55.0       # SR-014
TEMP_EMERGENCY = 60.0         # SR-024
SENSOR_RANGE = (-40.0, 100.0)  # SR-026
SENSOR_FAULT_DELAY_S = 2.0    # SR-026
EMS_TIMEOUT_S = 5.0           # SR-016
STOP_RAMP_KW_PER_S = 125.0    # SR-003: 1000 kW reaches 0 kW in 8 s
OVERPOWER_DELAY_S = 1.0       # SR-015
EVENT_LOG_SIZE = 1000         # SR-034

STANDBY, NORMAL, MAINTENANCE, EMERGENCY = "Standby", "Normal", "Maintenance", "Emergency"


@dataclass
class Inputs:
    """One controller cycle of input signals (see model/interfaces.sysml)."""
    ems_message: bool = True           # a valid EMS message arrived this cycle
    ems_setpoint_kw: float = 0.0
    ems_start: bool = False
    ems_stop: bool = False
    soc: float = 50.0                  # %
    cell_temp: Optional[float] = 25.0  # degC, None if the reading is missing
    measured_power_kw: float = 0.0     # at the connection point
    fire_alarm: bool = False
    estop: bool = False
    maintenance_switch: bool = False
    hvac_service_switch: bool = False
    reset: bool = False


@dataclass
class Outputs:
    inverter_setpoint_kw: float
    breaker_open: bool
    cooling_demand: float
    mode: str
    report: dict = field(default_factory=dict)


# ------------------------------------------------------------------ parts
class CommsWatchdog:
    def __init__(self):
        self.last_message_t = 0.0

    def update(self, inp, t):
        if inp.ems_message:
            self.last_message_t = t
        return t - self.last_message_t >= EMS_TIMEOUT_S                 # SR-016


class ProtectionMonitor:
    def __init__(self):
        self.invalid_since = None

    def evaluate(self, inp, t):
        """Returns (charge_cap, discharge_cap, reasons, emergency_cause, faults)."""
        charge_cap = discharge_cap = RATED_KW
        reasons, faults, emergency_cause = [], [], None
        temp = inp.cell_temp
        valid = temp is not None and SENSOR_RANGE[0] <= temp <= SENSOR_RANGE[1]

        if not valid:
            if self.invalid_since is None:
                self.invalid_since = t
            if t - self.invalid_since > SENSOR_FAULT_DELAY_S:          # SR-026
                charge_cap = discharge_cap = 500.0
                reasons.append("temperature sensor fault")
                faults.append(("F-SENSOR", temp))
            return charge_cap, discharge_cap, reasons, emergency_cause, faults
        self.invalid_since = None

        if temp > TEMP_EMERGENCY:                                       # SR-024
            emergency_cause = "cell over-temperature"
        if temp > TEMP_DERATE:                                          # SR-013
            charge_cap = discharge_cap = 500.0
            reasons.append("cell temperature above 45 degC")
            faults.append(("F-TEMP-HIGH", temp))
        if temp > TEMP_CHARGE_STOP:                                     # SR-014
            charge_cap = 0.0
            reasons.append("cell temperature above 55 degC")
        return charge_cap, discharge_cap, reasons, emergency_cause, faults


class CommandGate:
    def __init__(self):
        self.setpoint = 0.0
        self.over_since = None
        self.trim = 0.0

    @staticmethod
    def soc_limits(soc):
        """Directional limits: low SoC blocks discharge only, high SoC blocks charge only."""
        if soc <= SOC_MIN:                                              # SR-009
            discharge = 0.0
        elif soc < SOC_DERATE_LOW:                                      # SR-007
            discharge = RATED_KW * (soc - SOC_MIN) / (SOC_DERATE_LOW - SOC_MIN)
        else:
            discharge = RATED_KW
        if soc >= SOC_MAX:                                              # SR-010
            charge = 0.0
        elif soc > SOC_DERATE_HIGH:                                     # SR-008
            charge = RATED_KW * (SOC_MAX - soc) / (SOC_MAX - SOC_DERATE_HIGH)
        else:
            charge = RATED_KW                                           # SR-011
        return charge, discharge

    def compute(self, inp, t, mode, stopping, comms_lost, charge_cap, discharge_cap):
        # SR-016, SR-018, SR-020, SR-023, SR-030: no power outside Normal mode
        if mode in (EMERGENCY, MAINTENANCE, STANDBY) or comms_lost:
            self.setpoint, self.trim, self.over_since = 0.0, 0.0, None
            return self.setpoint

        if stopping:                                                    # SR-003
            step = STOP_RAMP_KW_PER_S * CYCLE_S
            if abs(self.setpoint) <= step:
                self.setpoint = 0.0
            else:
                self.setpoint -= step if self.setpoint > 0 else -step
            return self.setpoint

        soc_charge, soc_discharge = self.soc_limits(inp.soc)
        charge_limit = min(RATED_KW, soc_charge, charge_cap)            # SR-012
        discharge_limit = min(RATED_KW, soc_discharge, discharge_cap)   # SR-012

        # SR-015: correct the setpoint if the inverter overshoots the connection capacity
        if abs(inp.measured_power_kw) > RATED_KW:
            if self.over_since is None:
                self.over_since = t
            if t - self.over_since > OVERPOWER_DELAY_S:
                self.trim = max(self.trim, abs(inp.measured_power_kw) - RATED_KW)
        else:
            self.over_since = None

        request = inp.ems_setpoint_kw
        if request >= 0:
            self.setpoint = max(0.0, min(request, discharge_limit) - self.trim)
        else:
            self.setpoint = -max(0.0, min(-request, charge_limit) - self.trim)
        return self.setpoint                                            # SR-001


class ModeManager:
    def __init__(self):
        self.mode = STANDBY
        self.stopping = False
        self.emergency_cause = None

    def before_gate(self, inp, comms_lost, protection_cause):
        trigger = None
        if inp.fire_alarm:
            trigger = "fire alarm"                                      # SR-019
        elif inp.estop:
            trigger = "emergency stop"                                  # SR-027
        elif protection_cause:
            trigger = protection_cause                                  # SR-024

        if trigger and self.mode != EMERGENCY:
            self.mode, self.stopping, self.emergency_cause = EMERGENCY, False, trigger
        elif self.mode == EMERGENCY:
            if inp.reset and trigger is None:                           # SR-028
                self.mode, self.emergency_cause = STANDBY, None
        elif self.mode == MAINTENANCE:
            if not inp.maintenance_switch:
                self.mode = STANDBY
        elif self.mode == STANDBY:
            if inp.maintenance_switch:                                  # SR-029
                self.mode = MAINTENANCE
            elif inp.ems_start and not comms_lost:                      # SR-002
                self.mode = NORMAL
        elif self.mode == NORMAL and inp.ems_stop:
            self.stopping = True

    def after_gate(self, setpoint, comms_lost):
        if self.mode == NORMAL and self.stopping and setpoint == 0.0:   # SR-004
            self.mode, self.stopping = STANDBY, False
        if self.mode == NORMAL and comms_lost and setpoint == 0.0:      # SR-017
            self.mode, self.stopping = STANDBY, False


class AuxCoordinator:
    def __init__(self):
        self.last_setpoint = 0.0

    def compute(self, inp, mode, setpoint):
        if mode == EMERGENCY:
            # SR-021: open only once power is already at zero, so the breaker
            # never interrupts full current. Power reaches zero first (SR-020).
            breaker_open = self.last_setpoint == 0.0
        else:
            breaker_open = mode == MAINTENANCE                          # SR-031

        temp = inp.cell_temp
        if mode == MAINTENANCE and inp.hvac_service_switch:
            cooling = 0.0
        elif temp is not None and temp > TEMP_COOLING:                  # SR-025, SR-032
            cooling = 1.0
        else:
            cooling = 0.3
        self.last_setpoint = setpoint
        return breaker_open, cooling


class Reporter:
    def __init__(self):
        self.event_log = deque(maxlen=EVENT_LOG_SIZE)                   # SR-034
        self.active_faults = set()

    def build(self, t, inp, mode, prev_mode, setpoint, charge_limit, discharge_limit,
              reasons, emergency_cause, faults):
        new_faults = []
        for code, value in faults:
            if code not in self.active_faults:                          # SR-033
                fault = {"code": code, "timestamp": round(t, 3), "value": value}
                new_faults.append(fault)
                self.event_log.append({"type": "fault", **fault})
        self.active_faults = {code for code, _ in faults}

        if mode != prev_mode:
            self.event_log.append({"type": "mode", "from": prev_mode, "to": mode,
                                   "timestamp": round(t, 3)})

        limit_reason = None
        if abs(setpoint) < abs(inp.ems_setpoint_kw):                    # SR-006
            if reasons:
                limit_reason = "; ".join(reasons)
            elif mode != NORMAL:
                limit_reason = f"{mode} mode"
            else:
                limit_reason = "state of charge limit"

        return {                                                        # SR-005
            "timestamp": round(t, 3),
            "soc": inp.soc,
            "available_charge_kw": charge_limit,
            "available_discharge_kw": discharge_limit,
            "mode": mode,
            "limit_reason": limit_reason,
            "emergency_cause": emergency_cause,                         # SR-022
            "faults": new_faults,                                       # SR-033
        }


# ------------------------------------------------------------------ controller
class BESSController:
    def __init__(self):
        self.t = 0.0
        self.watchdog = CommsWatchdog()
        self.protection = ProtectionMonitor()
        self.command_gate = CommandGate()
        self.mode_manager = ModeManager()
        self.aux_coordinator = AuxCoordinator()
        self.reporter = Reporter()

    @property
    def mode(self):
        return self.mode_manager.mode

    def step(self, inp):
        """Run one 100 ms controller cycle."""
        self.t = round(self.t + CYCLE_S, 6)
        prev_mode = self.mode

        comms_lost = self.watchdog.update(inp, self.t)
        charge_cap, discharge_cap, reasons, cause, faults = self.protection.evaluate(inp, self.t)
        self.mode_manager.before_gate(inp, comms_lost, cause)

        setpoint = self.command_gate.compute(inp, self.t, self.mode, self.mode_manager.stopping,
                                             comms_lost, charge_cap, discharge_cap)
        self.mode_manager.after_gate(setpoint, comms_lost)
        breaker_open, cooling = self.aux_coordinator.compute(inp, self.mode, setpoint)

        soc_charge, soc_discharge = CommandGate.soc_limits(inp.soc)
        report = self.reporter.build(self.t, inp, self.mode, prev_mode, setpoint,
                                     min(RATED_KW, soc_charge, charge_cap),
                                     min(RATED_KW, soc_discharge, discharge_cap),
                                     reasons, self.mode_manager.emergency_cause, faults)
        return Outputs(setpoint, breaker_open, cooling, self.mode, report)