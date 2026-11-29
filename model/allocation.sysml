package BESS_Allocation {
    doc /* Which controller part satisfies each system requirement.
         * Every SR-xxx appears exactly once; checked by tools/check_model.py. */

    private import BESS_Requirements::*;
    private import BESS_Structure::*;

    // ---------- commandGate: Checks, limits and forwards EMS setpoints ----------
    satisfy 'SR-001' by site.controller.commandGate;
    satisfy 'SR-003' by site.controller.commandGate;
    satisfy 'SR-007' by site.controller.commandGate;
    satisfy 'SR-008' by site.controller.commandGate;
    satisfy 'SR-009' by site.controller.commandGate;
    satisfy 'SR-010' by site.controller.commandGate;
    satisfy 'SR-011' by site.controller.commandGate;
    satisfy 'SR-012' by site.controller.commandGate;
    satisfy 'SR-015' by site.controller.commandGate;
    satisfy 'SR-018' by site.controller.commandGate;
    satisfy 'SR-020' by site.controller.commandGate;
    satisfy 'SR-023' by site.controller.commandGate;
    satisfy 'SR-030' by site.controller.commandGate;

    // ---------- protection: Temperature limits and sensor faults ----------
    satisfy 'SR-013' by site.controller.protection;
    satisfy 'SR-014' by site.controller.protection;
    satisfy 'SR-024' by site.controller.protection;
    satisfy 'SR-026' by site.controller.protection;

    // ---------- modeManager: Mode transitions ----------
    satisfy 'SR-002' by site.controller.modeManager;
    satisfy 'SR-004' by site.controller.modeManager;
    satisfy 'SR-017' by site.controller.modeManager;
    satisfy 'SR-019' by site.controller.modeManager;
    satisfy 'SR-027' by site.controller.modeManager;
    satisfy 'SR-028' by site.controller.modeManager;
    satisfy 'SR-029' by site.controller.modeManager;

    // ---------- watchdog: EMS communication loss ----------
    satisfy 'SR-016' by site.controller.watchdog;

    // ---------- auxCoordinator: Breaker and HVAC commands ----------
    satisfy 'SR-021' by site.controller.auxCoordinator;
    satisfy 'SR-025' by site.controller.auxCoordinator;
    satisfy 'SR-031' by site.controller.auxCoordinator;
    satisfy 'SR-032' by site.controller.auxCoordinator;

    // ---------- reporter: Reports and event log ----------
    satisfy 'SR-005' by site.controller.reporter;
    satisfy 'SR-006' by site.controller.reporter;
    satisfy 'SR-022' by site.controller.reporter;
    satisfy 'SR-033' by site.controller.reporter;
    satisfy 'SR-034' by site.controller.reporter;

}
