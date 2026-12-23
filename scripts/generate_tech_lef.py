
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TECH = ROOT / "tech"
OUTPUT = ROOT / "libs.tech/openroad/edu14_tech.lef"


def load_json(name):
    return json.loads((TECH / name).read_text())


def um(nm):
    return f"{nm / 1000:.6f}"


def rect(size_nm):
    half = size_nm / 2

    return (
        f"{um(-half)} {um(-half)} "
        f"{um(half)} {um(half)}"
    )


technology = load_json("technology.json")
layers = load_json("layers_v2.json")["routing_layers"]
vias = load_json("vias.json")["vias"]
rc_model = load_json("rc.json")["layers"]

tech = technology["technology"]
site = technology["standard_cell"]

assert len(layers) == 15
assert len(vias) == 14

lines = [
    "VERSION 5.8 ;",
    'BUSBITCHARS "[]" ;',
    'DIVIDERCHAR "/" ;',
    "",
    "UNITS",
    f"  DATABASE MICRONS {tech['dbu_per_micron']} ;",
    "END UNITS",
    "",
    f"MANUFACTURINGGRID {um(tech['manufacturing_grid_nm'])} ;",
    "",
]


# Routing and cut layers must appear in stack order.
for i, layer in enumerate(layers):
    name = layer["name"]
    rc = rc_model[name]

    lines.extend([
        f"LAYER {name}",
        "  TYPE ROUTING ;",
        f"  DIRECTION {layer['direction']} ;",
        f"  PITCH {um(layer['pitch'])} ;",
        f"  OFFSET {um(layer['offset'])} ;",
        f"  WIDTH {um(layer['width'])} ;",
        f"  SPACING {um(layer['spacing'])} ;",
        f"  RESISTANCE RPERSQ "
        f"{rc['sheet_resistance_ohm_sq']:.9f} ;",
        f"  CAPACITANCE CPERSQDIST "
        f"{rc['area_capacitance_pf_per_um2']:.12f} ;",
        f"  EDGECAPACITANCE "
        f"{rc['edge_capacitance_pf_per_um']:.12f} ;",
        f"END {name}",
        "",
    ])

    if i < len(vias):
        via = vias[i]
        name = via["name"]

        lines.extend([
            f"LAYER {name}",
            "  TYPE CUT ;",
            f"  SPACING {um(via['cut_spacing'])} ;",
            f"END {name}",
            "",
        ])


# Fixed default vias.
for i, via in enumerate(vias, start=1):
    name = f"VIA{i}_DEFAULT"

    cut = via["cut_size"]
    lower = cut + 2 * via["lower_enclosure"]
    upper = cut + 2 * via["upper_enclosure"]

    lines.extend([
        f"VIA {name} DEFAULT",
        f"  RESISTANCE {via['resistance']} ;",
        f"  LAYER met{i} ;",
        f"    RECT {rect(lower)} ;",
        f"  LAYER via{i} ;",
        f"    RECT {rect(cut)} ;",
        f"  LAYER met{i + 1} ;",
        f"    RECT {rect(upper)} ;",
        f"END {name}",
        "",
    ])


# Generated via rules.
for i, via in enumerate(vias, start=1):
    name = f"VIA{i}_GEN"

    lower = um(via["lower_enclosure"])
    upper = um(via["upper_enclosure"])

    cut = via["cut_size"]
    pitch = um(cut + via["cut_spacing"])

    lines.extend([
        f"VIARULE {name} GENERATE",
        f"  LAYER met{i} ;",
        f"    ENCLOSURE {lower} {lower} ;",
        f"  LAYER met{i + 1} ;",
        f"    ENCLOSURE {upper} {upper} ;",
        f"  LAYER via{i} ;",
        f"    RECT {rect(cut)} ;",
        f"    SPACING {pitch} BY {pitch} ;",
        f"    RESISTANCE {via['resistance']} ;",
        f"END {name}",
        "",
    ])


# Standard-cell placement site.
site_name = site["site_name"]

lines.extend([
    f"SITE {site_name}",
    "  CLASS CORE ;",
    "  SYMMETRY Y ;",
    f"  SIZE {um(site['site_width_nm'])} "
    f"BY {um(site['cell_height_nm'])} ;",
    f"END {site_name}",
    "",
    "END LIBRARY",
    "",
])

OUTPUT.parent.mkdir(parents=True, exist_ok=True)
OUTPUT.write_text("\n".join(lines))

print("=== EDU14 TECHNOLOGY LEF ===")
print(f"Routing layers : {len(layers)}")
print(f"Cut layers     : {len(vias)}")
print(f"Default vias   : {len(vias)}")
print(f"Via rules      : {len(vias)}")
print(f"Site           : {site_name}")
print(f"Output         : {OUTPUT}")
print("TECHNOLOGY LEF GENERATION PASS")

