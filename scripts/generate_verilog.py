
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "libs.ref/edu14_sc/verilog"

cells = json.loads(
    (ROOT / "tech/cells.json").read_text()
)["cells"]


def generate_cell(cell, blackbox=False):
    name = cell["name"]
    kind = cell["kind"]

    if kind == "physical":
        return ""

    lines = []

    if blackbox:
        lines.append("(* blackbox *)")

    ports = []

    for pin in cell["inputs"]:
        ports.append(f"    input wire {pin}")

    for pin in cell["outputs"]:
        dtype = (
            "reg"
            if kind == "sequential" and not blackbox
            else "wire"
        )

        ports.append(f"    output {dtype} {pin}")

    lines.append(f"module {name} (")
    lines.append(",\n".join(ports))
    lines.append("`ifdef USE_POWER_PINS")
    lines.append("    , input wire VDD")
    lines.append("    , input wire VSS")
    lines.append("`endif")
    lines.append(");")

    if blackbox:
        lines.append("endmodule")
        return "\n".join(lines)

    if kind == "combinational":
        for pin, function in cell["functions"].items():
            # Liberty inversion becomes bitwise inversion.
            expression = function.replace("!", "~")

            lines.append(
                f"    assign {pin} = {expression};"
            )

    elif kind == "tie":
        for pin, value in cell["functions"].items():
            lines.append(
                f"    assign {pin} = 1'b{value};"
            )

    elif kind == "clock_gating":
        enable = cell["enable"]
        if cell["test_enable"]:
            enable += f' | {cell["test_enable"]}'

        lines.append("    reg IQ;")
        lines.append("    always @* begin")
        lines.append(f"        if (!CLK) IQ <= {enable};")
        lines.append("    end")
        lines.append("    assign GCLK = CLK & IQ;")

    elif kind == "sequential":
        lines.append("    always @(posedge CLK) begin")

        for i, (data, output) in enumerate(zip(
            cell["data_pins"],
            cell["outputs"],
        )):
            if cell["scan"]:
                scan_data = (
                    "SI" if i == 0
                    else cell["outputs"][i - 1]
                )

                expression = (
                    f"SE ? {scan_data} : {data}"
                )

            else:
                expression = data

            enable = cell.get("enable_pin")
            if enable:
                expression = (
                    f"{enable} ? {data} : {output}"
                )

            lines.append(
                f"        {output} <= {expression};"
            )

        lines.append("    end")

    lines.append("endmodule")

    return "\n".join(lines)


OUTPUT.mkdir(parents=True, exist_ok=True)

for filename, blackbox in [
    ("edu14_sc.v", False),
    ("edu14_sc__blackbox.v", True),
]:
    modules = [
        generate_cell(cell, blackbox)
        for cell in cells
        if cell["kind"] != "physical"
    ]

    expected = sum(
        cell["kind"] != "physical"
        for cell in cells
    )
    assert len(modules) == expected

    path = OUTPUT / filename
    path.write_text("\n\n".join(modules) + "\n")

    print(f"Generated {len(modules)} modules: {path}")

print("EDU14 VERILOG GENERATION PASS")

