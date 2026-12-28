#!/usr/bin/env python3
"""Prove generated EDU14 Verilog cells equivalent to independent references."""

import argparse
import concurrent.futures
import json
import subprocess
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


def expression(text):
    return text.replace("!", "~")


def module_header(cell, suffix="__reference"):
    inputs = [
        f"    input wire {pin}"
        for pin in cell["inputs"]
    ]
    outputs = []

    for pin in cell["outputs"]:
        data_type = (
            "reg"
            if cell["kind"] == "sequential"
            else "wire"
        )
        outputs.append(
            f"    output {data_type} {pin}"
        )

    ports = ",\n".join(inputs + outputs)
    return (
        f"module {cell['name']}{suffix} (\n"
        f"{ports}\n"
        ");\n"
    )


def reference_module(cell):
    kind = cell["kind"]
    lines = [module_header(cell)]

    if kind in ("combinational", "tie"):
        for output, function in cell["functions"].items():
            if function in ("0", "1"):
                value = f"1'b{function}"
            else:
                value = expression(function)
            lines.append(
                f"    assign {output} = {value};"
            )

    elif kind == "clock_gating":
        enable = cell["enable"]
        if cell.get("test_enable"):
            enable += f" | {cell['test_enable']}"

        lines.extend([
            "    reg IQ;",
            "    always @* begin",
            f"        if (!CLK) IQ <= {enable};",
            "    end",
            "    assign GCLK = CLK & IQ;",
        ])

    elif kind == "sequential":
        lines.append("    always @(posedge CLK) begin")

        for data, output in zip(
            cell["data_pins"],
            cell["outputs"],
        ):
            if cell.get("enable_pin"):
                expression_text = (
                    f"{cell['enable_pin']} "
                    f"? {data} : {output}"
                )
            else:
                expression_text = data

            if cell.get("scan"):
                scan_input = (
                    "SI"
                    if output == cell["outputs"][0]
                    else cell["outputs"][
                        cell["outputs"].index(output) - 1
                    ]
                )
                expression_text = (
                    f"SE ? {scan_input} : {data}"
                )

            lines.append(
                f"        {output} <= {expression_text};"
            )

        lines.append("    end")

    else:
        raise RuntimeError(
            f"Unsupported cell kind: {cell['name']} {kind}"
        )

    lines.append("endmodule")
    return "\n".join(lines)


def run_equivalence(cell, functional, references, yosys, work_dir):
    name = cell["name"]
    work = work_dir / "jobs"
    work.mkdir(parents=True, exist_ok=True)
    log_path = work / f"{name}.log"

    sequential = cell["kind"] in (
        "sequential",
        "clock_gating",
    )
    commands = [
        f'read_verilog "{functional}"',
        f'read_verilog "{references}"',
        "proc",
        "opt",
    ]

    if cell["kind"] == "clock_gating":
        commands.append("async2sync")

    commands.extend([
        (
            f"equiv_make {name}__reference "
            f"{name} equivalence"
        ),
        "hierarchy -top equivalence",
        "equiv_simple -undef",
    ])

    if sequential:
        commands.append("equiv_induct -seq 4")

    commands.append("equiv_status -assert")

    process = subprocess.run(
        [yosys, "-Q", "-T", "-p", "; ".join(commands)],
        cwd=work_dir,
        text=True,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        check=False,
    )
    log_path.write_text(process.stdout)

    return {
        "cell": name,
        "kind": cell["kind"],
        "passed": process.returncode == 0,
        "returncode": process.returncode,
        "log": str(log_path),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--yosys",
        default="yosys",
        help="Yosys executable",
    )
    parser.add_argument(
        "--jobs",
        type=int,
        default=4,
    )
    parser.add_argument(
        "--output",
        type=Path,
        default=ROOT / "build/cell_equivalence",
    )
    parser.add_argument(
        "--match",
        help="Only check cell names matching this substring",
    )
    args = parser.parse_args()

    cells = json.loads(
        (ROOT / "tech/cells.json").read_text()
    )["cells"]
    logical = [
        cell
        for cell in cells
        if cell["kind"] != "physical"
        and (
            not args.match
            or args.match in cell["name"]
        )
    ]

    output = args.output.expanduser().resolve()
    output.mkdir(parents=True, exist_ok=True)
    functional = (
        ROOT / "libs.ref/edu14_sc/verilog/edu14_sc.v"
    )
    references = output / "references.v"
    references.write_text(
        "\n\n".join(
            reference_module(cell)
            for cell in logical
        ) + "\n"
    )

    results = []

    with concurrent.futures.ThreadPoolExecutor(
        max_workers=max(1, args.jobs)
    ) as pool:
        futures = [
            pool.submit(
                run_equivalence,
                cell,
                functional,
                references,
                args.yosys,
                output,
            )
            for cell in logical
        ]

        for future in concurrent.futures.as_completed(futures):
            result = future.result()
            results.append(result)
            state = "PASS" if result["passed"] else "FAIL"
            print(
                f"{state:4} {result['cell']}",
                flush=True,
            )

    results.sort(key=lambda result: result["cell"])
    failed = [
        result for result in results
        if not result["passed"]
    ]
    report = {
        "total": len(results),
        "passed": len(results) - len(failed),
        "failed": len(failed),
        "results": results,
    }
    (output / "report.json").write_text(
        json.dumps(report, indent=2) + "\n"
    )

    print(
        f"\nEquivalence: "
        f"{report['passed']}/{report['total']} passed"
    )

    if failed:
        print("\nFailed cells:")
        for result in failed:
            print(
                f"  {result['cell']}: {result['log']}"
            )
        raise SystemExit(1)

    print("EDU14 CELL EQUIVALENCE PASS")


if __name__ == "__main__":
    main()
