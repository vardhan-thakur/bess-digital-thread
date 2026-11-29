# Requirements file schema

`requirements.yaml` is the single source of truth. ReqIF and SysML v2 files are generated from it; never edit those by hand.

## Needs

| Field | Rule |
|-------|------|
| `id` | `N-` followed by two digits, matching the ConOps concern number (N-07 comes from SC-07) |
| `stakeholder` | One of the stakeholders in `docs/conops.md` |
| `concern` | The SC-xx ID it comes from |
| `text` | The stakeholder's words. No "shall", no numbers, no design |

## Requirements

| Field | Rule |
|-------|------|
| `id` | `SR-` followed by three digits, unique, never reused |
| `parent` | The need it is derived from |
| `pattern` | One EARS pattern: `ubiquitous`, `event-driven`, `state-driven`, `unwanted-behaviour`, `optional-feature` |
| `text` | One sentence, "shall" exactly once, subject "the BESS controller", values with units |
| `rationale` | Why the requirement exists and where its numbers come from |
| `verification` | `Test`, `Analysis`, `Inspection` or `Demonstration` |
| `verification_question` | A yes/no question whose answer proves the requirement is met |

## EARS templates

| Pattern | Template |
|---------|----------|
| Ubiquitous | The BESS controller shall ... |
| Event-driven | When `<trigger>`, the BESS controller shall ... |
| State-driven | While `<state>`, the BESS controller shall ... |
| Unwanted behaviour | If `<unwanted condition>`, then the BESS controller shall ... |
| Optional feature | Where `<feature is included>`, the BESS controller shall ... |