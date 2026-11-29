"""Small helpers shared by the verification tests."""

from sim.controller import BESSController, Inputs, CYCLE_S


def run(ctrl, seconds, **signals):
    """Run the controller for `seconds` with the same input signals every cycle."""
    return [ctrl.step(Inputs(**signals)) for _ in range(round(seconds / CYCLE_S))]


def started(**signals):
    """A controller that has received an EMS start command and is in Normal mode."""
    ctrl = BESSController()
    ctrl.step(Inputs(ems_start=True, **signals))
    assert ctrl.mode == "Normal"
    return ctrl


def cycles(seconds):
    """Number of controller cycles in a time span."""
    return round(seconds / CYCLE_S)