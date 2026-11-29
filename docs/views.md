# Model views

Generated from `model/*.sysml` by `tools/gen_views.py`. Do not edit by hand.
These are views of the textual SysML v2 model, not official SysML graphical notation.

## Structure

```mermaid
flowchart LR
    subgraph ctrl["controller : BESSController"]
        direction TB
        commandGate["commandGate : CommandGate"]
        protection["protection : ProtectionMonitor"]
        modeManager["modeManager : ModeManager"]
        watchdog["watchdog : CommsWatchdog"]
        auxCoordinator["auxCoordinator : AuxCoordinator"]
        reporter["reporter : Reporter"]
    end
    ports(["ports<br/>emsPort : EMSPort<br/>bmsPort : BMSPort<br/>inverterPort : InverterPort<br/>hvacPort : HVACPort<br/>firePort : FireSystemPort<br/>breakerPort : BreakerPort<br/>panelPort : OperatorPanelPort"])
    ports --- ctrl
    ems["ems : EMS"]:::external
    ports -.- ems
    battery["battery : BatteryWithBMS"]:::external
    ports -.- battery
    inverter["inverter : Inverter"]:::external
    ports -.- inverter
    hvac["hvac : HVAC"]:::external
    ports -.- hvac
    fireSystem["fireSystem : FireSystem"]:::external
    ports -.- fireSystem
    breaker["breaker : GridBreaker"]:::external
    ports -.- breaker
    panel["panel : OperatorPanel"]:::external
    ports -.- panel
    classDef external fill:#eee,stroke:#999,color:#333
```

## Operating modes

```mermaid
stateDiagram-v2
    [*] --> standby
    standby --> normal : startCommand (SR-002)
    normal --> standby : stopComplete (SR-004)
    normal --> standby : commsLost (SR-017)
    standby --> maintenance : maintenanceOn (SR-029)
    maintenance --> standby : maintenanceOff (ConOps)
    standby --> emergency : tripFromStandby (SR-019, SR-024, SR-027)
    normal --> emergency : tripFromNormal (SR-019, SR-024, SR-027)
    maintenance --> emergency : tripFromMaintenance (SR-019, SR-024, SR-027)
    emergency --> standby : resetCleared (SR-028)
```
