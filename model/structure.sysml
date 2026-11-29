package BESS_Structure {
    doc /* Structure of the BESS site and the BESS controller.
         * External parts are outside the system boundary (see docs/conops.md). */

    private import BESS_Interfaces::*;

    // ---------- external systems (outside the boundary) ----------
    part def EMS { doc /* Energy management system: sends setpoints, decides trading. */ }
    part def BatteryWithBMS { doc /* Battery racks and battery management system. */ }
    part def Inverter { doc /* Power conversion system (PCS), DC to AC. */ }
    part def HVAC { doc /* Container cooling. */ }
    part def FireSystem { doc /* Fire detection and suppression. */ }
    part def GridBreaker { doc /* Grid connection breaker. */ }
    part def OperatorPanel { doc /* Maintenance switch, emergency stop, alarm reset. */ }

    // ---------- the controller and its six functions ----------
    part def CommandGate { doc /* Checks every EMS setpoint and forwards, limits or rejects it. */ }
    part def ProtectionMonitor { doc /* Watches SoC and cell temperatures, triggers limits and faults. */ }
    part def ModeManager { doc /* Owns the operating mode: Standby, Normal, Maintenance, Emergency. */ }
    part def CommsWatchdog { doc /* Detects loss of EMS communication. */ }
    part def AuxCoordinator { doc /* Drives the HVAC and the grid breaker. */ }
    part def Reporter { doc /* Sends status, limits, faults and logs to the EMS. */ }

    part def BESSController {
        doc /* The system of interest. */
        port emsPort : EMSPort;
        port bmsPort : BMSPort;
        port inverterPort : InverterPort;
        port hvacPort : HVACPort;
        port firePort : FireSystemPort;
        port breakerPort : BreakerPort;
        port panelPort : OperatorPanelPort;

        part commandGate : CommandGate;
        part protection : ProtectionMonitor;
        part modeManager : ModeManager;
        part watchdog : CommsWatchdog;
        part auxCoordinator : AuxCoordinator;
        part reporter : Reporter;
    }

    // ---------- the whole site ----------
    part def BESSSite {
        part controller : BESSController;
        part ems : EMS;
        part battery : BatteryWithBMS;
        part inverter : Inverter;
        part hvac : HVAC;
        part fireSystem : FireSystem;
        part breaker : GridBreaker;
        part panel : OperatorPanel;
    }

    part site : BESSSite;
}