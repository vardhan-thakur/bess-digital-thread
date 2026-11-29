"""Generate model/requirements.sysml from requirements/requirements.yaml.

The YAML file is the single source of truth. Never edit requirements.sysml by hand:
change the YAML, then run this script again.

Usage:
    python tools/gen_sysml_requirements.py
"""

from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
SOURCE = ROOT / "requirements" / "requirements.yaml"
TARGET = ROOT / "model" / "requirements.sysml"


def doc_text(text):
    """Make text safe inside a SysML /* ... */ comment."""
    return str(text).replace("*/", "* /")


def main():
    with open(SOURCE, encoding="utf-8") as f:
        data = yaml.safe_load(f)

    lines = [
        "// GENERATED FILE. Do not edit by hand.",
        "// Source: requirements/requirements.yaml, generator: tools/gen_sysml_requirements.py",
        "",
        "package BESS_Requirements {",
        "    doc /* Stakeholder needs and system requirements of the BESS controller. */",
        "",
    ]

    for need in data["needs"]:
        lines += [
            f"    requirement '{need['id']}' {{",
            f"        doc /* {doc_text(need['text'])} */",
            "    }",
            "",
        ]

    for req in data["requirements"]:
        lines += [
            f"    requirement '{req['id']}' {{",
            f"        doc /* {doc_text(req['text'])}",
            f"             * Derived from: {req['parent']}. Verification: {req['verification']}. */",
            "    }",
            "",
        ]

    lines.append("}")
    TARGET.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"Wrote {len(data['needs'])} needs and {len(data['requirements'])} "
          f"requirements to {TARGET.relative_to(ROOT)}")


if __name__ == "__main__":
    main()