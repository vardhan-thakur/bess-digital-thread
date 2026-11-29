# BESS Digital Thread

![digital-thread](https://github.com/vardhan-thakur/bess-digital-thread/actions/workflows/digital-thread.yml/badge.svg)

An end-to-end requirements-to-verification pipeline for a battery energy storage system (BESS) controller: stakeholder needs and EARS requirements exchanged as ReqIF, a SysML v2 textual model with satisfy links, a Python simulation of the controller, and verification tests tagged by requirement ID.

The aim is to show traceability from stakeholder concern to verified evidence, using only open tools and public information.

| | |
|---|---|
| Stakeholder concerns | 11 (`docs/conops.md`) |
| Needs / system requirements | 11 / 34 (`requirements/requirements.yaml`) |
| Requirements satisfied by a model part | 34 of 34 (`model/allocation.sysml`) |
| Verification | 37 automated tests, 1 inspection record |

## The digital thread

```mermaid
flowchart LR
    A[ConOps<br/>docs/conops.md] --> B[Needs and requirements<br/>requirements.yaml]
    B --> C[ReqIF export<br/>bess.reqif]
    B --> D[SysML v2 model<br/>model/*.sysml]
    D --> E[Controller simulation<br/>sim/]
    B --> F[Tests tagged by requirement<br/>verification/]
    E --> F
```

Model views (structure and operating modes) are in [`docs/views.md`](docs/views.md).

## Selected results

**Fire alarm:** power reaches zero before the grid breaker opens, so the breaker never interrupts full current (SR-020, SR-021).

![Emergency sequence](docs/figures/emergency_sequence.png)

**Overheating container:** power is halved at 45 °C and the unit trips at 60 °C (SR-013, SR-024).

![Thermal scenario](docs/figures/thermal_scenario.png)

**Full discharge:** power fades as SoC approaches the 10 % floor. Linear derating never quite reaches the floor, a finding recorded in [`sim/README.md`](sim/README.md).

![SoC derating](docs/figures/soc_derating.png)

## How to run

```
pip install -r requirements-dev.txt
python tools/check_requirements.py requirements/requirements.yaml
python tools/export_reqif.py
python tools/gen_sysml_requirements.py
python tools/check_model.py
pytest
python tools/plot_scenarios.py
python tools/gen_views.py
```

## Status

Requirements, model, simulation, verification and CI complete. Full traceability matrix: [reports/traceability.md](reports/traceability.md).