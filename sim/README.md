# Simulation

`controller.py` implements the BESS controller with one class per part of the SysML model
(`model/structure.sysml`). Every line that satisfies a requirement carries its ID in a comment.

`battery.py` is a deliberately simple plant model used by the scenario tests.

## Limits of the battery model

- One lumped cell temperature; no temperature spread across racks
- No cell balancing, no voltage model, no ageing
- Inverter follows the setpoint instantly and without losses
- Heating and cooling coefficients are illustrative, not fitted to a real product

Tests that depend on these simplifications would need re-running against a real plant model
or hardware before any claim about a real system.

## Findings

- **Linear SoC derating never quite reaches the floor.** With power proportional to the
  distance from 10 % SoC (SR-007), discharge slows exponentially and SoC only approaches
  10 %. The requirement is met (SoC never goes below 10 %), but a real design would add a
  small dead band so the unit reports "empty" in finite time.
  Found by `verification/test_scenarios.py::test_full_power_discharge_never_empties_below_soc_floor`.