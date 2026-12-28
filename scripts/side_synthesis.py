#!/usr/bin/env python3
"""Map a representative RTL block with Yosys for each EDU14 corner."""

import argparse
import json
import subprocess
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CATALOG = json.loads(
    (ROOT / "tech/cells.json").read_text()
)["cells"]
CORNER_DATA = json.loads(
    (ROOT / "tech/corners.json").read_text()
)
CELL_BY_NAME = {cell["name"]: cell for cell in CATALOG}
NEW_FAMILIES = {
    "AOI21",
    "OAI21",
    "AOI22",
    "OAI22",
    "AO22",
    "OA22",
    "HA",
    "FA",
    "EDFF",
}
CLOCK_FAMILIES = {
    "CLKBUF",
    "CLKINV",
    "ICG",
    "ICGT",
}


def run_yosys(yosys, script, cwd):
    try:
        process = subprocess.run(
            [yosys, "-s", str(script)],
            cwd=cwd,
            text=True,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            check=False,
        )
    except FileNotFoundError as error:
        raise RuntimeError(
            f"Yosys executable not found: {yosys}. "
            "Enter the LibreLane Nix environment first."
        ) from error

    if process.returncode:
        print(process.stdout)
        raise RuntimeError(f"Yosys failed for {script}")

    return process.stdout


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--yosys",
        default="yosys",
        help="Yosys executable",
    )
    parser.add_argument(
        "--corner",
        action="append",
        help="Corner to test; may be repeated",
    )
    parser.add_argument(
        "--output",
        type=Path,
        default=ROOT / "build/side_synthesis",
    )
    args = parser.parse_args()

    output = args.output.expanduser().resolve()
    output.mkdir(parents=True, exist_ok=True)

    corners = (
        args.corner
        if args.corner
        else [corner["name"] for corner in CORNER_DATA["corners"]]
    )

    available = {
        corner["name"] for corner in CORNER_DATA["corners"]
    }
    unknown = sorted(set(corners) - available)

    if unknown:
        raise RuntimeError(
            f"Unknown corners: {unknown}"
        )

    rtl = ROOT / "scripts/tests/side_synthesis.v"
    results = {}

    for corner in corners:
        full_liberty = (
            ROOT / "libs.ref/edu14_sc/lib"
            / f"edu14_sc__{corner}.lib"
        )
        liberty = (
            ROOT / "libs.ref/edu14_sc/lib"
            / f"edu14_sc__{corner}__abc.lib"
        )

        for path in (full_liberty, liberty):
            if not path.is_file():
                raise FileNotFoundError(path)

        corner_dir = output / corner
        corner_dir.mkdir(parents=True, exist_ok=True)

        script = corner_dir / "side_synthesis.ys"
        mapped_json = corner_dir / "mapped.json"
        mapped_verilog = corner_dir / "mapped.v"
        logfile = corner_dir / "yosys.log"

        script.write_text(f"""
read_verilog "{rtl}"
hierarchy -check -top side_synthesis
synth -top side_synthesis -flatten -noabc
dfflibmap -liberty "{liberty}"
abc -liberty "{liberty}"
setundef -zero
hilomap -singleton -hicell TIEHI_X1 Y -locell TIELO_X1 Y
read_liberty -lib "{liberty}"
hierarchy -check -top side_synthesis
clean
check -assert
write_json "{mapped_json}"
write_verilog -noattr -noexpr -nodec "{mapped_verilog}"
stat
""".strip() + "\n")

        log = run_yosys(args.yosys, script, corner_dir)
        logfile.write_text(log)

        modules = json.loads(
            mapped_json.read_text()
        )["modules"]
        cells = modules["side_synthesis"]["cells"]
        distribution = Counter(
            cell["type"] for cell in cells.values()
        )

        unknown_cells = sorted(
            name
            for name in distribution
            if not name.startswith("$") and name not in CELL_BY_NAME
        )

        if unknown_cells:
            raise RuntimeError(
                f"Mapped unknown cells: {unknown_cells}"
            )

        clock_devices = {
            name: count
            for name, count in sorted(distribution.items())
            if CELL_BY_NAME.get(name, {}).get("family") in CLOCK_FAMILIES
        }
        if clock_devices:
            raise RuntimeError(
                f"Synthesis used forbidden clock devices for {corner}: "
                f"{clock_devices}"
            )

        selected_new = {
            name: count
            for name, count in sorted(distribution.items())
            if CELL_BY_NAME.get(name, {}).get("family") in NEW_FAMILIES
        }

        results[corner] = {
            "full_liberty": str(full_liberty),
            "liberty": str(liberty),
            "total_cells": sum(distribution.values()),
            "cell_distribution": dict(
                sorted(distribution.items())
            ),
            "clock_devices_used": clock_devices,
            "selected_new_families": selected_new,
        }

        print(f"\n=== {corner} ===")
        print(f"Mapped cells: {sum(distribution.values())}")

        for name, count in sorted(distribution.items()):
            print(f"  {name:20s} {count}")

        if not selected_new:
            print("  New complex/adder/enable families selected: none")
        else:
            print("  Selected new families:")

            for name, count in selected_new.items():
                print(f"    {name:20s} {count}")

    report = {
        "design": "side_synthesis",
        "corners": results,
        "selected_new_cells_by_corner": {
            corner: data["selected_new_families"]
            for corner, data in results.items()
        },
    }
    report_path = output / "report.json"
    report_path.write_text(
        json.dumps(report, indent=4) + "\n"
    )

    print(f"\nReport: {report_path}")
    print("EDU14 SIDE SYNTHESIS COMPLETED")


if __name__ == "__main__":
    main()
