"""Generate diagram views from the SysML v2 model into docs/views.md.

GitHub renders the Mermaid code blocks as diagrams. These are views generated
from the textual model, not official SysML graphical notation.

Usage:
    python tools/gen_views.py
"""

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MODEL = ROOT / "model"
TARGET = ROOT / "docs" / "views.md"


def block(text, header):
    """Body of the first '{ ... }' block that follows `header` (brace-matched)."""
    start = text.index("{", text.index(header))
    depth = 0
    for i in range(start, len(text)):
        depth += {"{": 1, "}": -1}.get(text[i], 0)
        if depth == 0:
            return text[start + 1:i]
    raise ValueError(f"unclosed block after {header}")


def usages(body, kind):
    """(name, type) pairs for lines like '    part name : Type;' at the top level of body."""
    return re.findall(rf"^\s*{kind}\s+(\w+)\s*:\s*(\w+)\s*;", body, re.M)


def structure_view():
    text = (MODEL / "structure.sysml").read_text(encoding="utf-8")
    controller = block(text, "part def BESSController")
    site = block(text, "part def BESSSite")

    lines = ["flowchart LR"]
    lines.append('    subgraph ctrl["controller : BESSController"]')
    lines.append("        direction TB")
    for name, typ in usages(controller, "part"):
        lines.append(f'        {name}["{name} : {typ}"]')
    lines.append("    end")
    ports = usages(controller, "port")
    port_list = "<br/>".join(f"{n} : {t}" for n, t in ports)
    lines.append(f'    ports(["ports<br/>{port_list}"])')
    lines.append("    ports --- ctrl")
    for name, typ in usages(site, "part"):
        if typ != "BESSController":
            lines.append(f'    {name}["{name} : {typ}"]:::external')
            lines.append(f"    ports -.- {name}")
    lines.append("    classDef external fill:#eee,stroke:#999,color:#333")
    return "\n".join(lines)


def state_view():
    text = (MODEL / "behaviour.sysml").read_text(encoding="utf-8")
    body = block(text, "state def ControllerModes")
    initial = re.search(r"entry;\s*then\s+(\w+)\s*;", body).group(1)

    lines = ["stateDiagram-v2", f"    [*] --> {initial}"]
    label = ""
    for line in body.splitlines():
        comment = re.match(r"\s*//\s*(.+)", line)
        if comment:
            ids = re.findall(r"SR-\d{3}", comment.group(1))
            label = ", ".join(ids) if ids else "ConOps"
        t = re.match(r"\s*transition\s+(\w+)\s+first\s+(\w+)\s+then\s+(\w+)\s*;", line)
        if t:
            name, source, target = t.groups()
            lines.append(f"    {source} --> {target} : {name} ({label})")
    return "\n".join(lines)


def main():
    content = [
        "# Model views",
        "",
        "Generated from `model/*.sysml` by `tools/gen_views.py`. Do not edit by hand.",
        "These are views of the textual SysML v2 model, not official SysML graphical notation.",
        "",
        "## Structure",
        "",
        "```mermaid",
        structure_view(),
        "```",
        "",
        "## Operating modes",
        "",
        "```mermaid",
        state_view(),
        "```",
        "",
    ]
    TARGET.write_text("\n".join(content), encoding="utf-8")
    print(f"Wrote structure and mode views to {TARGET.relative_to(ROOT)}")


if __name__ == "__main__":
    main()