"""Export requirements/requirements.yaml to ReqIF (requirements/bess.reqif).

ReqIF is the OMG standard exchange format imported by DOORS, Polarion and Codebeamer.
Needs and requirements become SPEC-OBJECTs; each requirement's parent link becomes
a SPEC-RELATION; the document tree nests each requirement under its need.

Usage:
    python tools/export_reqif.py
Validate:
    reqif validate --use-reqif-schema requirements/bess.reqif
"""

from datetime import datetime, timezone
from pathlib import Path
import xml.etree.ElementTree as ET

import yaml

ROOT = Path(__file__).resolve().parent.parent
SOURCE = ROOT / "requirements" / "requirements.yaml"
TARGET = ROOT / "requirements" / "bess.reqif"
NS = "http://www.omg.org/spec/ReqIF/20110401/reqif.xsd"
NOW = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%S+00:00")

# Attributes carried by each kind of object: (ReqIF identifier, YAML field)
NEED_ATTRS = [("AD-NEED-ID", "id"), ("AD-NEED-STAKEHOLDER", "stakeholder"),
              ("AD-NEED-CONCERN", "concern"), ("AD-NEED-TEXT", "text")]
REQ_ATTRS = [("AD-REQ-ID", "id"), ("AD-REQ-TEXT", "text"),
             ("AD-REQ-PATTERN", "pattern"), ("AD-REQ-RATIONALE", "rationale"),
             ("AD-REQ-VERIFICATION", "verification"),
             ("AD-REQ-VQUESTION", "verification_question")]


# ---------------------------------------------------------------- piece 1
def add(parent, tag, text=None, **attrs):
    """Create a child element. Attribute names use _ for - (LONG_NAME -> LONG-NAME)."""
    el = ET.SubElement(parent, tag,
                       {k.replace("_", "-"): str(v) for k, v in attrs.items()})
    if text is not None:
        el.text = text
    return el


def build_header(root):
    header = add(add(root, "THE-HEADER"), "REQ-IF-HEADER", IDENTIFIER="HEADER-BESS")
    add(header, "CREATION-TIME", NOW)
    add(header, "REQ-IF-TOOL-ID", "bess-digital-thread export_reqif.py")
    add(header, "REQ-IF-VERSION", "1.0")
    add(header, "SOURCE-TOOL-ID", "requirements.yaml")
    add(header, "TITLE", "BESS controller requirements")


def build_types(content):
    datatypes = add(content, "DATATYPES")
    add(datatypes, "DATATYPE-DEFINITION-STRING", IDENTIFIER="DT-STRING",
        LAST_CHANGE=NOW, LONG_NAME="String", MAX_LENGTH="10000")

    spec_types = add(content, "SPEC-TYPES")
    for type_id, name, attrs in [("SOT-NEED", "Stakeholder need", NEED_ATTRS),
                                 ("SOT-REQ", "System requirement", REQ_ATTRS)]:
        sot = add(spec_types, "SPEC-OBJECT-TYPE", IDENTIFIER=type_id,
                  LAST_CHANGE=NOW, LONG_NAME=name)
        defs = add(sot, "SPEC-ATTRIBUTES")
        for attr_id, field in attrs:
            ad = add(defs, "ATTRIBUTE-DEFINITION-STRING", IDENTIFIER=attr_id,
                     LAST_CHANGE=NOW, LONG_NAME=field)
            add(add(ad, "TYPE"), "DATATYPE-DEFINITION-STRING-REF", "DT-STRING")
    add(spec_types, "SPEC-RELATION-TYPE", IDENTIFIER="SRT-DERIVED",
        LAST_CHANGE=NOW, LONG_NAME="derived from")
    add(spec_types, "SPECIFICATION-TYPE", IDENTIFIER="ST-DOC",
        LAST_CHANGE=NOW, LONG_NAME="Requirements specification")


# ---------------------------------------------------------------- piece 2
def build_objects(content, needs, reqs):
    objects = add(content, "SPEC-OBJECTS")
    for items, type_id, attrs in [(needs, "SOT-NEED", NEED_ATTRS),
                                  (reqs, "SOT-REQ", REQ_ATTRS)]:
        for item in items:
            so = add(objects, "SPEC-OBJECT", IDENTIFIER=f"SO-{item['id']}",
                     LAST_CHANGE=NOW)
            values = add(so, "VALUES")
            for attr_id, field in attrs:
                av = add(values, "ATTRIBUTE-VALUE-STRING", THE_VALUE=item[field])
                add(add(av, "DEFINITION"), "ATTRIBUTE-DEFINITION-STRING-REF", attr_id)
            add(add(so, "TYPE"), "SPEC-OBJECT-TYPE-REF", type_id)


def build_relations(content, reqs):
    relations = add(content, "SPEC-RELATIONS")
    for r in reqs:
        rel = add(relations, "SPEC-RELATION",
                  IDENTIFIER=f"REL-{r['id']}-{r['parent']}", LAST_CHANGE=NOW)
        add(add(rel, "SOURCE"), "SPEC-OBJECT-REF", f"SO-{r['id']}")
        add(add(rel, "TARGET"), "SPEC-OBJECT-REF", f"SO-{r['parent']}")
        add(add(rel, "TYPE"), "SPEC-RELATION-TYPE-REF", "SRT-DERIVED")


def build_specification(content, needs, reqs):
    spec = add(add(content, "SPECIFICATIONS"), "SPECIFICATION",
               IDENTIFIER="SPEC-BESS", LAST_CHANGE=NOW,
               LONG_NAME="BESS controller requirements")
    add(add(spec, "TYPE"), "SPECIFICATION-TYPE-REF", "ST-DOC")
    top = add(spec, "CHILDREN")
    for n in needs:
        h = add(top, "SPEC-HIERARCHY", IDENTIFIER=f"H-{n['id']}", LAST_CHANGE=NOW)
        add(add(h, "OBJECT"), "SPEC-OBJECT-REF", f"SO-{n['id']}")
        kids = [r for r in reqs if r["parent"] == n["id"]]
        if kids:
            children = add(h, "CHILDREN")
            for r in kids:
                hr = add(children, "SPEC-HIERARCHY", IDENTIFIER=f"H-{r['id']}",
                         LAST_CHANGE=NOW)
                add(add(hr, "OBJECT"), "SPEC-OBJECT-REF", f"SO-{r['id']}")


# ---------------------------------------------------------------- piece 3
def main():
    with open(SOURCE, encoding="utf-8") as f:
        data = yaml.safe_load(f)
    needs, reqs = data["needs"], data["requirements"]

    ET.register_namespace("", NS)
    root = ET.Element(f"{{{NS}}}REQ-IF")
    build_header(root)
    content = add(add(root, "CORE-CONTENT"), "REQ-IF-CONTENT")
    build_types(content)
    build_objects(content, needs, reqs)
    build_relations(content, reqs)
    build_specification(content, needs, reqs)

    tree = ET.ElementTree(root)
    ET.indent(tree, space="  ")
    tree.write(TARGET, encoding="UTF-8", xml_declaration=True)
    print(f"Wrote {len(needs)} needs, {len(reqs)} requirements and "
          f"{len(reqs)} relations to {TARGET.relative_to(ROOT)}")


if __name__ == "__main__":
    main()