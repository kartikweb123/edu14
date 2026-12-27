#!/usr/bin/env python3

import argparse
import os
import re
import shutil
import subprocess
import sys
import time

from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SCRIPTS = ROOT / "scripts"
BUILD = ROOT / "build"


def file_state(path):
    if not path.exists():
        return None

    stat = path.stat()

    return (
        stat.st_ino,
        stat.st_size,
        stat.st_mtime_ns,
    )


def run_stage(name, command, env, expected):
    print("\n" + "=" * 60, flush=True)
    print(f"STAGE: {name}", flush=True)
    print("=" * 60, flush=True)

    started = time.monotonic()

    previous = file_state(expected)

    subprocess.run(
        command,
        cwd=ROOT,
        env=env,
        check=True,
    )

    current = file_state(expected)

    if current is None:
        raise RuntimeError(
            f"Missing stage output: {expected}"
        )

    if expected.stat().st_size == 0:
        raise RuntimeError(
            f"Empty stage output: {expected}"
        )

    if current == previous:
        raise RuntimeError(
            f"Stage did not update its output: {expected}"
        )

    elapsed = time.monotonic() - started

    print(f"\nPASSED: {name}", flush=True)
    print(f"Runtime: {elapsed:.2f} seconds", flush=True)


def main():
    parser = argparse.ArgumentParser(
        description="edu14 v2 parasitic extraction"
    )

    parser.add_argument(
        "--design",
        required=True,
        help="Experiment or design identifier",
    )

    parser.add_argument(
        "--odb",
        required=True,
        type=Path,
        help="Routed OpenDB database",
    )

    parser.add_argument(
        "--output",
        type=Path,
        help="Output SPEF file",
    )

    parser.add_argument(
        "--corner",
        default=os.environ.get(
            "EDU14_CORNER", "tt_025C_0v80"
        ),
        help="EDU14 PVT corner used for cell and wire delays",
    )

    args = parser.parse_args()

    design = args.design

    if not re.fullmatch(
        r"[A-Za-z0-9_.-]+", design
    ) or design in (".", ".."):
        raise RuntimeError("Invalid design identifier")

    odb = args.odb.expanduser().resolve()

    output = (
        args.output.expanduser().resolve()
        if args.output
        else BUILD / f"{design}.spef"
    )

    if not odb.is_file():
        raise FileNotFoundError(odb)

    if not re.fullmatch(
        r"[A-Za-z0-9_.-]+", args.corner
    ):
        raise RuntimeError("Invalid corner identifier")

    rc_model = (
        ROOT / "tech" / f"rc_{args.corner}.json"
    )

    if not rc_model.is_file():
        raise FileNotFoundError(rc_model)

    openroad = shutil.which("openroad")

    if openroad is None:
        raise RuntimeError(
            "OpenROAD not found. Enter the LibreLane Nix shell."
        )

    BUILD.mkdir(parents=True, exist_ok=True)

    intermediates = {
        BUILD / f"{design}_geometry.json",
        BUILD / f"{design}_terminal_map.json",
        BUILD / f"{design}_routing_graph.json",
        BUILD / f"{design}_rc.json",
    }

    if output == odb or output in intermediates:
        raise RuntimeError("Invalid output path")

    env = os.environ.copy()

    env["EDU14_DESIGN"] = design
    env["EDU14_ODB"] = str(odb)
    env["EDU14_SPEF"] = str(output)
    env["EDU14_CORNER"] = args.corner

    python = sys.executable

    stages = [
        (
            "Geometry extraction",
            [
                openroad,
                "-exit",
                "-python",
                str(SCRIPTS / "extract_geometry.py"),
            ],
            BUILD / f"{design}_geometry.json",
        ),
        (
            "Terminal mapping",
            [
                python,
                str(SCRIPTS / "map_terminals.py"),
            ],
            BUILD / f"{design}_terminal_map.json",
        ),
        (
            "Routing graph construction",
            [
                python,
                str(SCRIPTS / "build_routing_graph.py"),
            ],
            BUILD / f"{design}_routing_graph.json",
        ),
        (
            "RC extraction",
            [
                python,
                str(SCRIPTS / "extract_rc.py"),
            ],
            BUILD / f"{design}_rc.json",
        ),
        (
            "SPEF generation",
            [
                python,
                str(SCRIPTS / "write_spef.py"),
            ],
            output,
        ),
    ]

    started = time.monotonic()

    for name, command, expected in stages:
        run_stage(name, command, env, expected)

    elapsed = time.monotonic() - started

    print("\n" + "=" * 60)

    print("EDU14 RC EXTRACTION COMPLETED")
    print("Design:", design)
    print("ODB:", odb)
    print("Corner:", args.corner)
    print("SPEF:", output)
    print("Size:", output.stat().st_size, "bytes")
    print(f"Total runtime: {elapsed:.2f} seconds")

    print("=" * 60)


if __name__ == "__main__":
    main()
