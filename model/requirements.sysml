// GENERATED FILE. Do not edit by hand.
// Source: requirements/requirements.yaml, generator: tools/gen_sysml_requirements.py

package BESS_Requirements {
    doc /* Stakeholder needs and system requirements of the BESS controller. */

    requirement 'N-01' {
        doc /* The asset owner needs the unit to deliver the charge and discharge power the EMS requests, so that trades are fulfilled. */
    }

    requirement 'N-02' {
        doc /* The asset owner needs the EMS to know at all times how much power and energy the battery can really deliver. */
    }

    requirement 'N-03' {
        doc /* The asset owner needs the battery to last its planned lifetime. */
    }

    requirement 'N-04' {
        doc /* The battery supplier needs the cells to stay within the warranty limits for state of charge, temperature and charge rate. */
    }

    requirement 'N-05' {
        doc /* The grid operator needs the power exchanged at the connection point to stay within the agreed connection capacity. */
    }

    requirement 'N-06' {
        doc /* The grid operator needs the unit to behave predictably when it loses contact with the EMS. */
    }

    requirement 'N-07' {
        doc /* The fire and safety authority needs the unit to be made electrically safe and disconnected from the grid as soon as a fire is detected. */
    }

    requirement 'N-08' {
        doc /* The fire and safety authority needs the cells to be kept away from temperatures where thermal runaway becomes likely. */
    }

    requirement 'N-09' {
        doc /* The fire and safety authority needs any person on site to be able to stop all power flow at once. */
    }

    requirement 'N-10' {
        doc /* The maintenance technician needs no power to flow while work is being done on the unit. */
    }

    requirement 'N-11' {
        doc /* The maintenance technician needs alarms and faults to be reported clearly enough to find the cause. */
    }

    requirement 'SR-001' {
        doc /* When an EMS power setpoint is received in Normal mode, the BESS controller shall send the limited setpoint to the inverter within 200 ms.
             * Derived from: N-01. Verification: Test. */
    }

    requirement 'SR-002' {
        doc /* When the EMS sends a start command in Standby mode and no limit is violated, the BESS controller shall enter Normal mode within 1 s.
             * Derived from: N-01. Verification: Test. */
    }

    requirement 'SR-003' {
        doc /* When the EMS sends a stop command in Normal mode, the BESS controller shall ramp the power setpoint to 0 kW within 10 s.
             * Derived from: N-01. Verification: Test. */
    }

    requirement 'SR-004' {
        doc /* When the power setpoint reaches 0 kW after an EMS stop command, the BESS controller shall enter Standby mode within 1 s.
             * Derived from: N-01. Verification: Test. */
    }

    requirement 'SR-005' {
        doc /* The BESS controller shall report the state of charge, available charge power and available discharge power to the EMS at least once every 1 s.
             * Derived from: N-02. Verification: Test. */
    }

    requirement 'SR-006' {
        doc /* When the BESS controller sends the inverter a setpoint lower than the EMS setpoint, the BESS controller shall report the limiting reason to the EMS within 1 s.
             * Derived from: N-02. Verification: Test. */
    }

    requirement 'SR-007' {
        doc /* While the state of charge is below 15 %, the BESS controller shall limit discharge power linearly from 1000 kW at 15 % to 0 kW at 10 %.
             * Derived from: N-03. Verification: Test. */
    }

    requirement 'SR-008' {
        doc /* While the state of charge is above 85 %, the BESS controller shall limit charge power linearly from 1000 kW at 85 % to 0 kW at 90 %.
             * Derived from: N-03. Verification: Test. */
    }

    requirement 'SR-009' {
        doc /* While the state of charge is at or below 10 %, the BESS controller shall limit discharge power to 0 kW.
             * Derived from: N-03. Verification: Test. */
    }

    requirement 'SR-010' {
        doc /* While the state of charge is at or above 90 %, the BESS controller shall limit charge power to 0 kW.
             * Derived from: N-03. Verification: Test. */
    }

    requirement 'SR-011' {
        doc /* While the state of charge is below 15 %, the BESS controller shall permit charge power up to 1000 kW.
             * Derived from: N-03. Verification: Test. */
    }

    requirement 'SR-012' {
        doc /* The BESS controller shall limit charge power and discharge power to a maximum of 1000 kW.
             * Derived from: N-04. Verification: Test. */
    }

    requirement 'SR-013' {
        doc /* While any cell temperature is above 45 °C, the BESS controller shall limit charge power and discharge power to 500 kW.
             * Derived from: N-04. Verification: Test. */
    }

    requirement 'SR-014' {
        doc /* If any cell temperature exceeds 55 °C, then the BESS controller shall limit charge power to 0 kW within 1 s.
             * Derived from: N-04. Verification: Test. */
    }

    requirement 'SR-015' {
        doc /* If the measured power at the connection point exceeds 1000 kW for longer than 1 s, then the BESS controller shall reduce the inverter setpoint by the excess within 1 s.
             * Derived from: N-05. Verification: Test. */
    }

    requirement 'SR-016' {
        doc /* If no valid message is received from the EMS for 5 s, then the BESS controller shall set the power setpoint to 0 kW within 200 ms.
             * Derived from: N-06. Verification: Test. */
    }

    requirement 'SR-017' {
        doc /* When the power setpoint reaches 0 kW after an EMS communication loss, the BESS controller shall enter Standby mode within 1 s.
             * Derived from: N-06. Verification: Test. */
    }

    requirement 'SR-018' {
        doc /* While in Standby mode after an EMS communication loss, the BESS controller shall keep the power setpoint at 0 kW until an EMS start command is received.
             * Derived from: N-06. Verification: Test. */
    }

    requirement 'SR-019' {
        doc /* If the fire detection system raises a fire alarm, then the BESS controller shall enter Emergency mode within 100 ms.
             * Derived from: N-07. Verification: Test. */
    }

    requirement 'SR-020' {
        doc /* When the BESS controller enters Emergency mode, the BESS controller shall set the power setpoint to 0 kW within 200 ms.
             * Derived from: N-07. Verification: Test. */
    }

    requirement 'SR-021' {
        doc /* When the BESS controller enters Emergency mode, the BESS controller shall command the grid connection breaker to open within 500 ms.
             * Derived from: N-07. Verification: Test. */
    }

    requirement 'SR-022' {
        doc /* When the BESS controller enters Emergency mode, the BESS controller shall report the triggering cause to the EMS within 1 s.
             * Derived from: N-07. Verification: Test. */
    }

    requirement 'SR-023' {
        doc /* While in Emergency mode, the BESS controller shall reject every EMS power setpoint.
             * Derived from: N-07. Verification: Test. */
    }

    requirement 'SR-024' {
        doc /* If any cell temperature exceeds 60 °C, then the BESS controller shall enter Emergency mode within 100 ms.
             * Derived from: N-08. Verification: Test. */
    }

    requirement 'SR-025' {
        doc /* When the highest cell temperature exceeds 35 °C, the BESS controller shall send the maximum cooling demand to the HVAC within 5 s.
             * Derived from: N-08. Verification: Test. */
    }

    requirement 'SR-026' {
        doc /* If a cell temperature reading is missing or outside -40 °C to 100 °C for longer than 2 s, then the BESS controller shall limit charge power and discharge power to 500 kW.
             * Derived from: N-08. Verification: Test. */
    }

    requirement 'SR-027' {
        doc /* If the emergency stop button is pressed, then the BESS controller shall enter Emergency mode within 100 ms.
             * Derived from: N-09. Verification: Test. */
    }

    requirement 'SR-028' {
        doc /* While in Emergency mode, the BESS controller shall change to Standby mode only after a reset on the local operator panel while no Emergency trigger is active.
             * Derived from: N-09. Verification: Test. */
    }

    requirement 'SR-029' {
        doc /* When the maintenance switch is turned on in Standby mode, the BESS controller shall enter Maintenance mode within 1 s.
             * Derived from: N-10. Verification: Test. */
    }

    requirement 'SR-030' {
        doc /* While in Maintenance mode, the BESS controller shall keep the power setpoint at 0 kW.
             * Derived from: N-10. Verification: Test. */
    }

    requirement 'SR-031' {
        doc /* While in Maintenance mode, the BESS controller shall keep the grid connection breaker open.
             * Derived from: N-10. Verification: Test. */
    }

    requirement 'SR-032' {
        doc /* While in Maintenance mode with the HVAC service switch off, the BESS controller shall keep sending a cooling demand to the HVAC.
             * Derived from: N-10. Verification: Test. */
    }

    requirement 'SR-033' {
        doc /* When a fault is detected, the BESS controller shall report the fault code, timestamp and measured value to the EMS within 1 s.
             * Derived from: N-11. Verification: Test. */
    }

    requirement 'SR-034' {
        doc /* The BESS controller shall store at least the last 1000 mode changes and faults with their timestamps.
             * Derived from: N-11. Verification: Inspection. */
    }

}
