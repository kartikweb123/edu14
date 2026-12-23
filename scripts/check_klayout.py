"""Run with klayout -b -r scripts/check_klayout.py [-rd def_file=design.def]."""

import json
import re
from collections import Counter
from pathlib import Path

import pya

ROOT = Path(__file__).resolve().parents[1]
OUTPUT = Path(globals().get("output_dir", ROOT / "build/klayout")).resolve()
OUTPUT.mkdir(parents=True, exist_ok=True)
CELLS = json.loads((ROOT / "tech/cells.json").read_text())["cells"]
VIAS = json.loads((ROOT / "tech/vias.json").read_text())["vias"]
LAYERS = json.loads((ROOT / "libs.tech/klayout/layers.json").read_text())["layers"]
TECH = pya.Technology()
TECH.load(str(ROOT / "libs.tech/klayout/edu14.lyt"))
TECH.default_base_path = str(ROOT / "libs.tech/klayout")


def options():
    load = TECH.load_layout_options
    config = load.lefdef_config
    config.lef_files = [TECH.eff_path(path) for path in config.lef_files]
    for path in config.lef_files:
        if not Path(path).is_file():
            raise RuntimeError(f"Technology did not resolve LEF path: {path}")
    load.lefdef_config = config
    return load


def count_shapes(layout, cell):
    return {
        layout.get_info(index).to_s(): sum(
            1 for shape in cell.begin_shapes_rec(index) if not shape.shape().is_text()
        )
        for index in layout.layer_indexes()
    }


def read_def(path):
    layout = pya.Layout()
    layout.read(str(path), options())
    if abs(layout.dbu - 0.001) > 1e-12:
        raise RuntimeError(f"Wrong layout units: {layout.dbu}")
    top = layout.top_cell()
    if top is None or top.bbox().empty():
        raise RuntimeError(f"Empty imported layout: {path}")
    return layout, top


def fixture():
    path = OUTPUT / "all_cells_and_vias.def"
    lines = [
        "VERSION 5.8 ;", 'DIVIDERCHAR "/" ;', 'BUSBITCHARS "[]" ;',
        "DESIGN edu14_all_cells_and_vias ;", "UNITS DISTANCE MICRONS 1000 ;",
        "DIEAREA ( 0 0 ) ( 200000 50000 ) ;",
        f"COMPONENTS {len(CELLS)} ;",
    ]
    for index, cell in enumerate(CELLS):
        x, y = (index % 10) * 20000, (index // 10) * 2000
        lines.append(f'- u_{cell["name"]} {cell["name"]} + PLACED ( {x} {y} ) N ;')
    lines += ["END COMPONENTS", f"NETS {len(VIAS)} ;"]
    for index, via in enumerate(VIAS, 1):
        x = index * 10000
        lines.append(
            f"- probe_{via['name']} + ROUTED met{index} "
            f"( {x} 40000 ) VIA{index}_DEFAULT ( {x + 1000} 40000 ) ;"
        )
    lines += ["END NETS", "END DESIGN"]
    path.write_text("\n".join(lines) + "\n")
    layout, top = read_def(path)
    for spec in CELLS:
        cell = layout.cell(spec["name"])
        if cell is None:
            raise RuntimeError(f"Missing library cell: {spec['name']}")
        expected_width = max(spec["sites"], 2 * len(spec["inputs"] + spec["outputs"]) + 1) * 80
        if (cell.bbox().width(), cell.bbox().height()) != (expected_width, 576):
            raise RuntimeError(f"Incorrect cell dimensions: {spec['name']}: {cell.bbox()}")
        if cell.shapes(layout.layer(1, 1)).size() != 2:
            raise RuntimeError(f"Missing VDD/VSS shapes: {spec['name']}")
        expected_pins = len(spec["inputs"] + spec["outputs"])
        if cell.shapes(layout.layer(5, 1)).size() != expected_pins:
            raise RuntimeError(f"Missing signal pin shapes: {spec['name']}")
    for index, via in enumerate(VIAS, 1):
        cell = layout.cell(f"VIA_VIA{index}_DEFAULT")
        if cell is None:
            raise RuntimeError(f"Missing via geometry: {via['name']}")
        cuts = list(cell.shapes(layout.layer(2 * index, 0)).each())
        if len(cuts) != 1 or (
            cuts[0].bbox().width(), cuts[0].bbox().height()
        ) != (via["cut_size"], via["cut_size"]):
            raise RuntimeError(f"Incorrect cut dimensions: {via['name']}")
        for number, enclosure in [
            (2 * index - 1, via["lower_enclosure"]),
            (2 * index + 1, via["upper_enclosure"]),
        ]:
            shapes = list(cell.shapes(layout.layer(number, 0)).each())
            expected_size = via["cut_size"] + 2 * enclosure
            if len(shapes) != 1 or (
                shapes[0].bbox().width(), shapes[0].bbox().height()
            ) != (expected_size, expected_size):
                raise RuntimeError(f"Incorrect via metal enclosure: {via['name']}")
    physical = {
        (layout.get_info(index).layer, layout.get_info(index).datatype):
        sum(1 for _ in top.begin_shapes_rec(index))
        for index in layout.layer_indexes()
    }
    for layer in LAYERS:
        if layer["kind"] in ("metal", "cut") and not physical.get((layer["number"], 0), 0):
            raise RuntimeError(f"Missing physical layer: {layer['name']}")
    layout.write(str(OUTPUT / "all_cells_and_vias.oas"))
    return {"cells_checked": len(CELLS), "default_vias_checked": len(VIAS),
            "physical_layers_checked": 29}


def design(path):
    layout, top = read_def(path)
    text = path.read_text()
    section = re.search(r"(?ms)^COMPONENTS\s+(\d+)\s*;(.*?)^END COMPONENTS", text)
    if not section:
        raise RuntimeError("Cannot find DEF components")
    expected = Counter(re.findall(r"(?m)^\s*-\s+\S+\s+(\S+)", section[2]))
    if sum(expected.values()) != int(section[1]):
        raise RuntimeError("DEF component count mismatch")
    masters = {cell["name"] for cell in CELLS}
    actual = Counter()
    via_instances = 0
    for inst in top.each_inst():
        name = inst.cell.name
        if name in masters:
            actual[name] += inst.size()
        elif name.startswith("VIA_"):
            via_instances += inst.size()
        else:
            raise RuntimeError(f"Unresolved or unexpected DEF cell: {name}")
    if expected != actual:
        raise RuntimeError(f"Imported component counts differ: expected={expected}, actual={actual}")
    shape_counts = count_shapes(layout, top)
    if via_instances == 0:
        raise RuntimeError("No routed via instances were imported")
    layout.write(str(OUTPUT / f"{top.name}.oas"))
    return {
        "def": str(path), "top": top.name, "dbu_um": layout.dbu,
        "component_instances": sum(actual.values()),
        "distinct_component_masters": len(actual),
        "via_instances": via_instances, "shapes_by_layer": shape_counts,
    }


result = {"klayout_version": pya.Application.instance().version(),
          "technology_base_path": TECH.base_path(), "fixture": fixture()}
if globals().get("def_file"):
    result["design"] = design(Path(def_file).expanduser().resolve())
(OUTPUT / "report.json").write_text(json.dumps(result, indent=2) + "\n")
print(json.dumps(result, indent=2))
print("EDU14 KLAYOUT IMPORT CHECK PASS")
