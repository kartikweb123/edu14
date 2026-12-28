
import json
from pathlib import Path

from cell_geometry import (
    cell_width_nm,
    cell_height_nm,
    pin_rectangles,
)

ROOT = Path(__file__).resolve().parents[1]

OUTPUT = ROOT / "libs.ref/edu14_sc/lef/edu14_sc.lef"

cells = json.loads(
    (ROOT / "tech/cells.json").read_text()
)["cells"]

technology = json.loads(
    (ROOT / "tech/technology.json").read_text()
)

sc = technology["standard_cell"]


def um(value):
    return f"{value / 1000:.6f}"


def rect(values):
    return " ".join(um(value) for value in values)


def emit_pin(name, direction, use, layer, geometry):
    return [
        f"  PIN {name}",
        f"    DIRECTION {direction} ;",
        f"    USE {use} ;",
        "    PORT",
        f"      LAYER {layer} ;",
        f"        RECT {rect(geometry)} ;",
        "    END",
        f"  END {name}",
    ]


lines = [
    "VERSION 5.8 ;",
    'BUSBITCHARS "[]" ;',
    'DIVIDERCHAR "/" ;',
    "",
]

for cell in cells:
    name = cell["name"]
    width = cell_width_nm(cell)
    height = cell_height_nm(cell)

    lef_class = cell.get("lef_class", "CORE")

    lines.extend([
        f"MACRO {name}",
        f"  CLASS {lef_class} ;",
        "  ORIGIN 0 0 ;",
        f"  SIZE {um(width)} BY {um(height)} ;",
        "  SYMMETRY X Y ;",
        f"  SITE {sc['site_name']} ;",
    ])

    # Signal pins.
    for pin, geometry in pin_rectangles(cell).items():
        direction = (
            "INPUT" if pin in cell["inputs"]
            else "OUTPUT"
        )

        clock_pins = [cell.get("clock", "CLK")]
        # TritonCTS 2026-02 requires buffer OUTPUT mterms to be SIGNAL.
        # Clock intent is carried by the input and the design's clock nets.
        if not (
            cell.get("clock_buffer", False)
            or cell.get("clock_inverter", False)
        ):
            clock_pins += cell.get("clock_outputs", [])
        if cell["kind"] == "clock_gating":
            clock_pins += cell["outputs"]
        use = "CLOCK" if pin in clock_pins else "SIGNAL"

        lines.extend(
            emit_pin(
                pin,
                direction,
                use,
                sc["signal_pin_layer"],
                geometry,
            )
        )

    # Power rails.
    rail_width = sc["power_rail_width_nm"]
    rail_layer = sc["power_rail_layer"]

    lines.extend(
        emit_pin(
            "VDD",
            "INOUT",
            "POWER",
            rail_layer,
            (0, height - rail_width, width, height),
        )
    )

    lines.extend(
        emit_pin(
            "VSS",
            "INOUT",
            "GROUND",
            rail_layer,
            (0, 0, width, rail_width),
        )
    )

    lines.extend([
        f"END {name}",
        "",
    ])

lines.extend(["END LIBRARY", ""])

OUTPUT.parent.mkdir(parents=True, exist_ok=True)
OUTPUT.write_text("\n".join(lines))

print(f"Generated {len(cells)} LEF macros")
print(f"Output: {OUTPUT}")
print("STANDARD CELL LEF GENERATION PASS")

