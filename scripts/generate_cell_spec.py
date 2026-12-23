
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "tech/cells.json"

STRENGTHS = [1, 2, 4, 8]
EXTENDED_STRENGTHS = [1, 2, 4, 8, 12, 16, 20]
ICG_STRENGTHS = [1, 2, 4, 8, 12]

cells = []


def add_cell(
    name,
    family,
    kind,
    strength,
    sites,
    inputs,
    outputs,
    functions=None,
    **extra,
):
    cell = {
        "name": name,
        "family": family,
        "kind": kind,
        "strength": strength,
        "sites": sites,
        "inputs": inputs,
        "outputs": outputs,
        "functions": functions or {},
    }

    cell.update(extra)
    cells.append(cell)


# Inverters and buffers.
for family in ["INV", "BUF"]:
    for strength in EXTENDED_STRENGTHS:
        function = "!A" if family == "INV" else "A"

        add_cell(
            name=f"{family}_X{strength}",
            family=family,
            kind="combinational",
            strength=strength,
            sites=2 + strength,
            inputs=["A"],
            outputs=["Y"],
            functions={"Y": function},
            delay_ns=0.015 if family == "INV" else 0.020,
        )


# Global-clock buffers, reserved for explicit instantiation rather than CTS.
for strength in [12, 20, 24]:
    add_cell(
        name=f"CLKBUF_X{strength}",
        family="CLKBUF",
        kind="combinational",
        strength=strength,
        sites=2 + strength,
        inputs=["A"],
        outputs=["Y"],
        functions={"Y": "A"},
        clock="A",
        clock_outputs=["Y"],
        clock_buffer=True,
        dont_use=True,
        delay_ns=0.020,
    )


# Multi-input logic gates.
GATES = {
    "NAND": ("&", True, 0.020),
    "NOR":  ("|", True, 0.025),
    "AND":  ("&", False, 0.030),
    "OR":   ("|", False, 0.035),
    "XOR":  ("^", False, 0.040),
    "XNOR": ("^", True, 0.040),
}

for family, (operator, invert, delay) in GATES.items():
    for count in [2, 3, 4]:
        inputs = list("ABCD"[:count])
        expression = f" {operator} ".join(inputs)

        if invert:
            expression = f"!({expression})"

        for strength in STRENGTHS:
            add_cell(
                name=f"{family}{count}_X{strength}",
                family=f"{family}{count}",
                kind="combinational",
                strength=strength,
                sites=2 + count * strength,
                inputs=inputs,
                outputs=["Y"],
                functions={"Y": expression},
                delay_ns=delay + 0.005 * (count - 2),
            )


# Multiplexers.
def mux_expression(inputs, selects):
    if len(inputs) == 1:
        return inputs[0]

    half = len(inputs) // 2
    select = selects[-1]

    low = mux_expression(inputs[:half], selects[:-1])
    high = mux_expression(inputs[half:], selects[:-1])

    return (
        f"((!{select} & ({low})) | "
        f"({select} & ({high})))"
    )


for count in [2, 4, 8]:
    data = [f"A{i}" for i in range(count)]

    select_count = count.bit_length() - 1
    selects = [f"S{i}" for i in range(select_count)]

    expression = mux_expression(data, selects)

    for strength in STRENGTHS:
        add_cell(
            name=f"MUX{count}_X{strength}",
            family=f"MUX{count}",
            kind="combinational",
            strength=strength,
            sites=2 + 2 * count * strength,
            inputs=data + selects,
            outputs=["Y"],
            functions={"Y": expression},
            delay_ns=0.035 + 0.015 * (select_count - 1),
        )


# Single-bit and multi-bit flip-flops.
for scan in [False, True]:
    family = "SDFF" if scan else "DFF"

    for bits in [1, 2, 4, 8]:
        data = (
            ["D"] if bits == 1
            else [f"D{i}" for i in range(bits)]
        )

        outputs = (
            ["Q"] if bits == 1
            else [f"Q{i}" for i in range(bits)]
        )

        inputs = data + ["CLK"]

        if scan:
            inputs += ["SI", "SE"]

        for strength in STRENGTHS:
            suffix = "" if bits == 1 else str(bits)

            sites = (
                4 + 4 * bits
                + 2 * bits * (strength - 1)
            )

            if scan:
                sites += 2 * bits

            add_cell(
                name=f"{family}{suffix}_X{strength}",
                family=family,
                kind="sequential",
                strength=strength,
                sites=sites,
                inputs=inputs,
                outputs=outputs,
                bits=bits,
                scan=scan,
                clock="CLK",
                data_pins=data,
                delay_ns=0.055,
                setup_ns=0.025,
                hold_ns=0.010,
            )


# Integrated clock gates for positive-edge clocked logic.
# Latch EN (or EN | TE) while CLK is low, then gate CLK with it.
for test_enable in [False, True]:
    family = "ICGT" if test_enable else "ICG"

    for strength in ICG_STRENGTHS:
        add_cell(
            name=f"{family}_X{strength}",
            family=family,
            kind="clock_gating",
            strength=strength,
            sites=6 + 2 * strength + (2 if test_enable else 0),
            inputs=["CLK", "EN"] + (["TE"] if test_enable else []),
            outputs=["GCLK"],
            functions={"GCLK": "CLK & IQ"},
            clock="CLK",
            enable="EN",
            test_enable="TE" if test_enable else None,
            delay_ns=0.030,
            setup_ns=0.025,
            hold_ns=0.010,
        )


# Constant cells.
for family, value in [("TIEHI", "1"), ("TIELO", "0")]:
    add_cell(
        name=f"{family}_X1",
        family=family,
        kind="tie",
        strength=1,
        sites=4,
        inputs=[],
        outputs=["Y"],
        functions={"Y": value},
    )


# Physical-only cells.
PHYSICAL = [
    ("TAP",    2, "CORE WELLTAP"),
    ("ENDCAP", 2, "ENDCAP PRE"),
    ("FILL",   1, "CORE SPACER"),
    ("DECAP",  4, "CORE SPACER"),
]

for family, sites, lef_class in PHYSICAL:
    add_cell(
        name=f"{family}_X1",
        family=family,
        kind="physical",
        strength=1,
        sites=sites,
        inputs=[],
        outputs=[],
        lef_class=lef_class,
    )


assert len(cells) == 149
assert len({cell["name"] for cell in cells}) == 149

OUTPUT.write_text(
    json.dumps({"cells": cells}, indent=4) + "\n"
)

print(f"Generated {len(cells)} cells")
print(f"Output: {OUTPUT}")

