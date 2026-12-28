
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "tech/cells.json"

DRIVE_STRENGTHS = [1, 2, 4, 6, 8, 12]
EXTENDED_STRENGTHS = [1, 2, 3, 4, 6, 8, 12, 16, 20, 24]
CLOCK_BUFFER_STRENGTHS = [8, 12, 16, 20, 24, 32]
ICG_STRENGTHS = [1, 2, 4, 6, 8, 12]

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


# Clock devices are reserved for explicit instantiation and CTS.  They are
# marked dont_use and omitted from the ABC synthesis Liberty views.
for family, function, device_flag in [
    ("CLKBUF", "A", "clock_buffer"),
    ("CLKINV", "!A", "clock_inverter"),
]:
    for strength in CLOCK_BUFFER_STRENGTHS:
        add_cell(
            name=f"{family}_X{strength}",
            family=family,
            kind="combinational",
            strength=strength,
            sites=2 + strength,
            inputs=["A"],
            outputs=["Y"],
            functions={"Y": function},
            clock="A",
            clock_outputs=["Y"],
            **{device_flag: True},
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

        for strength in DRIVE_STRENGTHS:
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


# Inverting and non-inverting compound gates used heavily by synthesis.
COMPLEX_GATES = {
    "AOI21": ("A1", "A2", "B"),
    "OAI21": ("A1", "A2", "B"),
    "AOI22": ("A1", "A2", "B1", "B2"),
    "OAI22": ("A1", "A2", "B1", "B2"),
    "AO22":  ("A1", "A2", "B1", "B2"),
    "OA22":  ("A1", "A2", "B1", "B2"),
}

COMPLEX_FUNCTIONS = {
    "AOI21": "!((A1 & A2) | B)",
    "OAI21": "!((A1 | A2) & B)",
    "AOI22": "!((A1 & A2) | (B1 & B2))",
    "OAI22": "!((A1 | A2) & (B1 | B2))",
    "AO22":  "((A1 & A2) | (B1 & B2))",
    "OA22":  "((A1 | A2) & (B1 | B2))",
}

for family, inputs in COMPLEX_GATES.items():
    for strength in DRIVE_STRENGTHS:
        add_cell(
            name=f"{family}_X{strength}",
            family=family,
            kind="combinational",
            strength=strength,
            sites=2 + len(inputs) * strength,
            inputs=list(inputs),
            outputs=["Y"],
            functions={"Y": COMPLEX_FUNCTIONS[family]},
            delay_ns=0.035,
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

    for strength in DRIVE_STRENGTHS:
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


# Half and full adders.
for family, inputs, functions, delay in [
    ("HA", ["A", "B"], {"S": "A ^ B", "CO": "A & B"}, 0.040),
    (
        "FA",
        ["A", "B", "CI"],
        {
            "S": "A ^ B ^ CI",
            "CO": "(A & B) | (A & CI) | (B & CI)",
        },
        0.055,
    ),
]:
    for strength in DRIVE_STRENGTHS:
        add_cell(
            name=f"{family}_X{strength}",
            family=family,
            kind="combinational",
            strength=strength,
            sites=2 + len(inputs) * strength,
            inputs=list(inputs),
            outputs=list(functions),
            functions=dict(functions),
            delay_ns=delay,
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

        for strength in DRIVE_STRENGTHS:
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


# Clock-enabled flip-flops. These expose an integrated enable pin so a
# synthesis flow can choose them instead of building an external mux.
for bits in [1, 2, 4, 8]:
    data = ["D"] if bits == 1 else [f"D{i}" for i in range(bits)]
    outputs = ["Q"] if bits == 1 else [f"Q{i}" for i in range(bits)]

    for strength in DRIVE_STRENGTHS:
        suffix = "" if bits == 1 else str(bits)
        sites = 6 + 4 * bits + 2 * bits * (strength - 1)

        add_cell(
            name=f"EDFF{suffix}_X{strength}",
            family="EDFF",
            kind="sequential",
            strength=strength,
            sites=sites,
            inputs=data + ["CLK", "EN"],
            outputs=outputs,
            bits=bits,
            scan=False,
            clock="CLK",
            data_pins=data,
            enable_pin="EN",
            delay_ns=0.060,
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
            dont_use=True,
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
    ("TAP",    1,  2, "CORE WELLTAP"),
    ("TAP",    2,  4, "CORE WELLTAP"),
    ("TAP",    4,  8, "CORE WELLTAP"),
    ("ENDCAP", 1,  2, "ENDCAP PRE"),
    ("ENDCAP", 2,  4, "ENDCAP PRE"),
    ("ENDCAP", 4,  8, "ENDCAP PRE"),
    ("FILL",   1,  1, "CORE SPACER"),
    ("FILL",   2,  2, "CORE SPACER"),
    ("FILL",   4,  4, "CORE SPACER"),
    ("FILL",   8,  8, "CORE SPACER"),
    ("DECAP",  2,  2, "CORE SPACER"),
    ("DECAP",  4,  4, "CORE SPACER"),
    ("DECAP",  8,  8, "CORE SPACER"),
    ("DECAP", 16, 16, "CORE SPACER"),
]

for family, strength, sites, lef_class in PHYSICAL:
    add_cell(
        name=f"{family}_X{strength}",
        family=family,
        kind="physical",
        strength=strength,
        sites=sites,
        inputs=[],
        outputs=[],
        lef_class=lef_class,
    )


assert len(cells) == len({cell["name"] for cell in cells})

OUTPUT.write_text(
    json.dumps({"cells": cells}, indent=4) + "\n"
)

print(f"Generated {len(cells)} cells")
print(f"Output: {OUTPUT}")

