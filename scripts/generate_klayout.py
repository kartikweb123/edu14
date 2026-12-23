"""Generate the educational LEF/DEF viewer technology (not a mask-layer PDK)."""

import json
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "libs.tech/klayout"
COLORS = [
    "#397fff", "#e04b4b", "#40b86a", "#df9a37", "#b96cdc",
    "#35bfc4", "#e46fa5", "#a8bc42", "#6487d9", "#d78c67",
    "#74bb9a", "#c2a6e2", "#bac7d8", "#e5cf63", "#7fd6ed",
]


def element(parent, name, value):
    node = ET.SubElement(parent, name)
    node.text = str(value)
    return node


def write_xml(path, root):
    ET.indent(root, space="  ")
    ET.ElementTree(root).write(path, encoding="utf-8", xml_declaration=True)


def main():
    OUTPUT.mkdir(parents=True, exist_ok=True)
    metals = json.loads((ROOT / "tech/layers_v2.json").read_text())["routing_layers"]
    vias = json.loads((ROOT / "tech/vias.json").read_text())["vias"]
    layers = []
    for index, metal in enumerate(metals, 1):
        layers.append({"name": metal["name"], "number": 2 * index - 1, "kind": "metal"})
        if index <= len(vias):
            layers.append({"name": vias[index - 1]["name"], "number": 2 * index, "kind": "cut"})
    layers += [
        {"name": "OUTLINE", "number": 1000, "kind": "outline"},
        {"name": "PLACEMENT_BLK", "number": 1001, "kind": "blockage"},
        {"name": "REGIONS", "number": 1002, "kind": "region"},
    ]
    (OUTPUT / "layers.json").write_text(json.dumps({
        "note": "Viewer-only synthetic numbering; not foundry mask or stream-out assignments.",
        "layers": layers,
        "datatypes": {"drawing": 0, "pin": 1, "label": 2, "obstruction": 3,
                      "blockage": 4, "fill": 5},
    }, indent=2) + "\n")

    tech = ET.Element("technology")
    for name, value in [
        ("name", "edu14"),
        ("description", "EDU14 synthetic LEF/DEF abstracts; not manufacturing layout"),
        ("dbu", "0.001"), ("base-path", ""),
        ("layer-properties_file", "edu14.lyp"),
        ("add-other-layers", "true"),
    ]:
        element(tech, name, value)
    reader = ET.SubElement(ET.SubElement(tech, "reader-options"), "lefdef")
    mapping = ";".join(f"'{layer['name']} : {layer['number']}/0'" for layer in layers)
    for name, value in [
        ("read-all-layers", "false"), ("layer-map", f"layer_map({mapping})"),
        ("dbu", "0.001"), ("produce-cell-outlines", "true"),
        ("cell-outline-layer", "OUTLINE"), ("produce-via-geometry", "true"),
        ("via_geometry-datatype-string", "0"), ("via_geometry-suffix-string", ""),
        ("produce-routing", "true"), ("routing-datatype-string", "0"),
        ("routing-suffix-string", ""), ("produce-special-routing", "true"),
        ("special-routing-datatype-string", "0"), ("special-routing-suffix-string", ""),
        ("produce-pins", "true"), ("pins-datatype-string", "1"),
        ("produce-lef-pins", "true"), ("lef_pins-datatype-string", "1"),
        ("produce-labels", "true"), ("labels-datatype", "2"),
        ("produce-lef-labels", "true"), ("lef-labels-datatype", "2"),
        ("produce-obstructions", "true"), ("obstructions-datatype", "3"),
        ("produce-blockages", "true"), ("blockages-datatype", "4"),
        ("produce-fills", "true"), ("fills-datatype-string", "5"),
        ("read-lef-with-def", "true"),
        ("lef-files", "../../libs.tech/openroad/edu14_tech.lef"),
        ("lef-files", "../../libs.ref/edu14_sc/lef/edu14_sc.lef"),
    ]:
        element(reader, name, value)
    write_xml(OUTPUT / "edu14.lyt", tech)

    properties = ET.Element("layer-properties")
    purposes = {0: "drawing", 1: "pin", 2: "label", 3: "obstruction", 4: "blockage", 5: "fill"}
    for layer in layers:
        datatypes = range(6) if layer["kind"] == "metal" else [0]
        color = COLORS[(layer["number"] // 2) % len(COLORS)]
        if layer["kind"] == "cut":
            color = "#d0d0d0"
        for datatype in datatypes:
            prop = ET.SubElement(properties, "properties")
            for name, value in [
                ("name", f"{layer['name']}.{purposes[datatype]}"),
                ("source", f"{layer['number']}/{datatype}@1"),
                ("frame-color", color), ("fill-color", color),
                ("dither-pattern", "I0" if layer["kind"] == "cut" else "I2"),
                ("visible", "true"), ("valid", "true"), ("transparent", "false"),
            ]:
                element(prop, name, value)
    write_xml(OUTPUT / "edu14.lyp", properties)
    print("EDU14 KLAYOUT TECHNOLOGY GENERATED (29 physical layers, 3 viewer layers)")


if __name__ == "__main__":
    main()
