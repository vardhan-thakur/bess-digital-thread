package BESS_Interfaces {
    doc /* Signals exchanged between the BESS controller and external systems.
         * Directions are from the controller's point of view.
         * Units in comments; power is positive for discharge. */

    private import ScalarValues::*;

    port def EMSPort {
        in attribute setpointPower : Real;          // kW
        in attribute startCommand : Boolean;
        in attribute stopCommand : Boolean;
        out attribute stateOfCharge : Real;         // %
        out attribute availableChargePower : Real;  // kW
        out attribute availableDischargePower : Real; // kW
        out attribute limitReason : String;
        out attribute faultReport : String;
        out attribute mode : String;
    }

    port def BMSPort {
        in attribute stateOfCharge : Real;          // %
        in attribute cellTemperatureMax : Real;     // degC
        in attribute temperatureSensorValid : Boolean;
    }

    port def InverterPort {
        out attribute powerSetpoint : Real;         // kW
        in attribute measuredPower : Real;          // kW, at connection point
    }

    port def HVACPort {
        out attribute coolingDemand : Real;         // 0.0 to 1.0
    }

    port def FireSystemPort {
        in attribute fireAlarm : Boolean;
    }

    port def BreakerPort {
        out attribute openCommand : Boolean;
    }

    port def OperatorPanelPort {
        in attribute emergencyStop : Boolean;
        in attribute maintenanceSwitch : Boolean;
        in attribute hvacServiceSwitch : Boolean;
        in attribute reset : Boolean;
    }
}