"""Traceability check between requirements/requirements.yaml and the SysML v2 model.

Checks that:
  1. model/requirements.sysml contains exactly the requirements in the YAML
     (it is generated, so a mismatch means someone forgot to re-run the generator)
  2. every system requirement is satisfied by exactly one controller part
  3. every 'satisfy' points at a part that exists in BESSController
  4. every controller part satisfies at least one requirement

It reads the model as text. SysML syntax itself is checked by Syside in VS Code.

Usage:
    python tools/check_model.py
Exit code 1 if any error is found.
"""

import re
import sys
from collections import defaultdict
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
YAML_FILE = ROOT / "requirements" / "requirements.yaml"
MODEL_DIR = ROOT / "model"

SATISFY = re.compile(r"satisfy\s+'(SR-\d{3})'\s+by\s+site\.controller\.(\w+)\s*;")
REQUIREMENT = re.compile(r"requirement\s+'((?:N|SR)-\d+)'")
CONTROLLER_BLOCK = re.compile(r"part def BESSController\s*\{(.*?)\n    \}", re.S)
PART_USAGE = re.compile(r"^\s*part\s+(\w+)\s*:", re.M)


def main():
    errors = []

    with open(YAML_FILE, encoding="utf-8") as f:
        data = yaml.safe_load(f)
    yaml_ids = {n["id"] for n in data["needs"]} | {r["id"] for r in data["requirements"]}
    sr_ids = sorted(r["id"] for r in data["requirements"])

    model_text = {p.name: p.read_text(encoding="utf-8") for p in MODEL_DIR.glob("*.sysml")}

    # 1. generated requirements file matches the YAML
    generated = set(REQUIREMENT.findall(model_text.get("requirements.sysml", "")))
    for rid in sorted(yaml_ids - generated):
        errors.append(f"{rid}: in YAML but missing from requirements.sysml (re-run the generator)")
    for rid in sorted(generated - yaml_ids):
        errors.append(f"{rid}: in requirements.sysml but not in YAML (re-run the generator)")

    # controller parts
    block = CONTROLLER_BLOCK.search(model_text.get("structure.sysml", ""))
    parts = set(PART_USAGE.findall(block.group(1))) if block else set()
    if not parts:
        errors.append("structure.sysml: no parts found in BESSController")

    # 2 and 3. satisfy links
    satisfied_by = defaultdict(list)
    for text in model_text.values():
        for rid, part in SATISFY.findall(text):
            satisfied_by[rid].append(part)
            if part not in parts:
                errors.append(f"{rid}: satisfied by '{part}', which is not a BESSController part")

    for rid in sr_ids:
        count = len(satisfied_by.get(rid, []))
        if count == 0:
            errors.append(f"{rid}: not satisfied by any part")
        elif count > 1:
            errors.append(f"{rid}: satisfied {count} times ({', '.join(satisfied_by[rid])})")
    for rid in sorted(set(satisfied_by) - set(sr_ids)):
        errors.append(f"{rid}: 'satisfy' refers to an unknown requirement")

    # 4. every part has a job
    used = {p for plist in satisfied_by.values() for p in plist}
    for part in sorted(parts - used):
        errors.append(f"{part}: controller part satisfies no requirement")

    for e in errors:
        print(f"ERROR  {e}")
    print(f"\nModel check: {len(sr_ids)} requirements, {len(parts)} controller parts, "
          f"{sum(len(v) for v in satisfied_by.values())} satisfy links, {len(errors)} errors.")
    sys.exit(1 if errors else 0)


if __name__ == "__main__":
    main()