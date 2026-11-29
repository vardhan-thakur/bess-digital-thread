"""Quality checker for requirements/requirements.yaml.

Usage:
    python tools/check_requirements.py requirements/requirements.yaml

Exit code 0 if no errors, 1 if errors found (CI fails on 1).
Warnings are shown but do not fail the run.
"""

import re
import sys
from pathlib import Path

import yaml

NEED_ID = re.compile(r"^N-\d{2}$")
REQ_ID = re.compile(r"^SR-\d{3}$")
WORDLISTS = Path(__file__).parent / "wordlists.yaml"

MANDATORY_FIELDS = ["id", "parent", "pattern", "text", "rationale",
                    "verification", "verification_question"]
VERIFICATION_METHODS = {"Test", "Analysis", "Inspection", "Demonstration"}

# How a requirement of each EARS pattern must start.
EARS = {
    "ubiquitous": re.compile(r"^The BESS controller shall "),
    "event-driven": re.compile(r"^When .+, the BESS controller shall "),
    "state-driven": re.compile(r"^While .+, the BESS controller shall "),
    "unwanted-behaviour": re.compile(r"^If .+, then the BESS controller shall "),
    "optional-feature": re.compile(r"^Where .+, the BESS controller shall "),
}


def load(path):
    with open(path, encoding="utf-8") as f:
        return yaml.safe_load(f)


def check_ids(items, pattern, example):
    errors = []
    seen = set()
    for item in items:
        item_id = str(item.get("id", "<missing>"))
        if not pattern.match(item_id):
            errors.append(f"{item_id}: ID must look like {example}")
        if item_id in seen:
            errors.append(f"{item_id}: duplicate ID")
        seen.add(item_id)
    return errors


def check_links(needs, reqs):
    errors = []
    need_ids = {n["id"] for n in needs}
    children = {nid: 0 for nid in need_ids}

    for r in reqs:
        parent = r.get("parent")
        if parent not in need_ids:
            errors.append(f"{r['id']}: parent '{parent}' is not a known need")
        else:
            children[parent] += 1

    for nid, count in sorted(children.items()):
        if count == 0:
            errors.append(f"{nid}: need has no derived requirement")
    return errors


def check_wording(reqs, words):
    errors = []
    for r in reqs:
        rid = r.get("id", "<missing>")

        for field in MANDATORY_FIELDS:
            if not str(r.get(field, "")).strip():
                errors.append(f"{rid}: missing or empty field '{field}'")

        if r.get("verification") not in VERIFICATION_METHODS:
            errors.append(f"{rid}: verification must be one of {sorted(VERIFICATION_METHODS)}")

        text = str(r.get("text", ""))
        lower = text.lower()

        shall_count = len(re.findall(r"\bshall\b", text))
        if shall_count != 1:
            errors.append(f"{rid}: must contain 'shall' exactly once (found {shall_count})")

        pattern = r.get("pattern")
        if pattern not in EARS:
            errors.append(f"{rid}: unknown EARS pattern '{pattern}'")
        elif not EARS[pattern].match(text):
            errors.append(f"{rid}: text does not follow the '{pattern}' EARS template")

        for w in words["vague_words"]:
            if re.search(rf"\b{re.escape(w)}\b", lower):
                errors.append(f"{rid}: vague word '{w}'")
        for phrase in words["escape_clauses"]:
            if phrase in lower:
                errors.append(f"{rid}: escape clause '{phrase}'")
    return errors


def check_warnings(reqs):
    warnings = []
    for r in reqs:
        rid = r.get("id", "<missing>")
        text = str(r.get("text", ""))
        if r.get("verification") in {"Test", "Analysis"} and not re.search(r"\d", text):
            warnings.append(f"{rid}: Test/Analysis requirement without a number; check it is measurable")
        if not text.endswith("."):
            warnings.append(f"{rid}: text should end with a full stop")
    return warnings


def main():
    if len(sys.argv) != 2:
        print("Usage: python tools/check_requirements.py requirements/requirements.yaml")
        sys.exit(2)

    path = sys.argv[1]
    data = load(path)
    words = load(WORDLISTS)
    needs = data["needs"]
    reqs = data["requirements"]

    errors = []
    errors += check_ids(needs, NEED_ID, "N-01")
    errors += check_ids(reqs, REQ_ID, "SR-001")
    errors += check_links(needs, reqs)
    errors += check_wording(reqs, words)
    warnings = check_warnings(reqs)

    for e in errors:
        print(f"ERROR    {e}")
    for w in warnings:
        print(f"WARNING  {w}")
    print(f"\nChecked {len(needs)} needs and {len(reqs)} requirements: "
          f"{len(errors)} errors, {len(warnings)} warnings.")
    sys.exit(1 if errors else 0)


if __name__ == "__main__":
    main()