package BESS_Behaviour {
    doc /* Operating modes of the BESS controller (docs/conops.md, section 4).
         * The comment above each transition names the requirement it implements. */

    state def ControllerModes {
        entry; then standby;

        state standby;
        state normal;
        state maintenance;
        state emergency;

        // SR-002: EMS start command, no limit violated
        transition startCommand first standby then normal;
        // SR-004: EMS stop command, power ramped to 0 kW
        transition stopComplete first normal then standby;
        // SR-017: EMS communication lost, power at 0 kW
        transition commsLost first normal then standby;
        // SR-029: maintenance switch on
        transition maintenanceOn first standby then maintenance;
        // ConOps: maintenance switch off
        transition maintenanceOff first maintenance then standby;
        // SR-019, SR-024, SR-027: fire alarm, cell above 60 degC or emergency stop
        transition tripFromStandby first standby then emergency;
        transition tripFromNormal first normal then emergency;
        transition tripFromMaintenance first maintenance then emergency;
        // SR-028: on-site reset with no trigger active
        transition resetCleared first emergency then standby;
    }
}
